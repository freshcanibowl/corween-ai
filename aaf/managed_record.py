"""Local-only managed-record execution firewall. Synthetic records, no external effects.
Proof-of-concept reviewer credential is a single shared secret, NOT real human identity.
"""
import hashlib, hmac, json, os, sqlite3, time
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4
from .trusted import canonical, digest, GateError, GENESIS

ALLOWED_TOOL = 'sandbox.update_managed_record'
ALLOWED_FIELDS = {'follow_up_status'}
ALLOWED_VALUES = {'needs_review', 'scheduled', 'closed'}

class ManagedRecordFirewall:
    def __init__(self, db_path=None, clock=None):
        self.path = str(db_path or os.getenv('COAI_TRUSTED_DB','.coai-local/trusted.sqlite3'))
        Path(self.path).parent.mkdir(parents=True,exist_ok=True)
        self.clock = clock or time.time
        with self._db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS managed_records (
                record_id TEXT PRIMARY KEY, version INTEGER NOT NULL, status TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS managed_actions (
                action_id TEXT PRIMARY KEY, contract TEXT NOT NULL, contract_hash TEXT NOT NULL,
                state TEXT NOT NULL, reason TEXT NOT NULL, approved_hash TEXT,
                approved_by TEXT, expires REAL NOT NULL, receipt TEXT);
            CREATE TABLE IF NOT EXISTS managed_events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT, action_id TEXT NOT NULL,
                kind TEXT NOT NULL, payload TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS managed_effects (
                action_id TEXT PRIMARY KEY, receipt TEXT NOT NULL);
            """)
            c.execute('INSERT OR IGNORE INTO managed_records VALUES (?,?,?)',('DEMO-CARE-001',1,'needs_review'))

    @contextmanager
    def _db(self):
        c=sqlite3.connect(self.path,timeout=10,isolation_level=None)
        c.row_factory=sqlite3.Row
        try:
            c.execute('PRAGMA busy_timeout=10000')
            yield c
            if c.in_transaction:c.commit()
        except Exception:
            if c.in_transaction:c.rollback()
            raise
        finally:c.close()
    def _event(self,c,aid,kind,payload):
        last=c.execute('SELECT seq,hash FROM managed_events ORDER BY seq DESC LIMIT 1').fetchone()
        seq=last['seq']+1 if last else 1
        prev=last['hash'] if last else GENESIS
        body={'seq':seq,'action_id':aid,'kind':kind,'payload':payload,'prev_hash':prev}
        h=digest(body)
        c.execute('INSERT INTO managed_events VALUES (?,?,?,?,?,?)',(seq,aid,kind,canonical(payload),prev,h))
    def _assert_audit_intact(self, c):
        """Fail closed before state changes when the local ledger is inconsistent.

        This checks only internal hash-chain consistency: an SQLite administrator
        could rewrite the entire chain. It does not provide immutable audit proof.
        Caller must already hold a BEGIN IMMEDIATE transaction to prevent local
        concurrent writes between validation and the protected mutation.
        """
        prev = GENESIS
        expected_seq = 1
        for row in c.execute('SELECT seq, action_id, kind, payload, prev_hash, hash FROM managed_events ORDER BY seq'):
            try:
                payload = json.loads(row['payload'])
                body = {'seq': expected_seq, 'action_id': row['action_id'],
                        'kind': row['kind'], 'payload': payload, 'prev_hash': prev}
                if (row['seq'] != expected_seq or row['prev_hash'] != prev
                        or not hmac.compare_digest(row['hash'], digest(body))):
                    raise GateError('audit integrity invalid; mutation blocked')
            except (TypeError, ValueError, KeyError, json.JSONDecodeError):
                raise GateError('audit integrity invalid; mutation blocked') from None
            prev = row['hash']
            expected_seq += 1

    def _row(self,c,aid):
        row=c.execute('SELECT * FROM managed_actions WHERE action_id=?',(aid,)).fetchone()
        if not row:raise GateError('unknown action')
        return row
    def policy(self,contract):
        if not isinstance(contract,dict) or set(contract)!={'tool','record_id','field','new_value','expected_version','reason','risk','nonce'}:
            return {'decision':'DENY','reason':'invalid contract shape'}
        if not isinstance(contract['tool'],str) or contract['tool']!=ALLOWED_TOOL:return {'decision':'DENY','reason':'tool not allowed'}
        if not isinstance(contract['record_id'],str) or contract['record_id']!='DEMO-CARE-001':return {'decision':'DENY','reason':'record outside synthetic allowlist'}
        if not isinstance(contract['field'],str) or contract['field'] not in ALLOWED_FIELDS:return {'decision':'DENY','reason':'field not allowed'}
        if not isinstance(contract['new_value'],str) or contract['new_value'] not in ALLOWED_VALUES:return {'decision':'DENY','reason':'value not allowed'}
        if type(contract['expected_version']) is not int or contract['expected_version']<1:
            return {'decision':'DENY','reason':'invalid version'}
        if not isinstance(contract['reason'],str) or not 5<=len(contract['reason'])<=300:
            return {'decision':'DENY','reason':'reason missing'}
        if contract['risk']!='high':return {'decision':'DENY','reason':'unexpected risk'}
        if not isinstance(contract['nonce'],str) or len(contract['nonce'])<8:return {'decision':'DENY','reason':'nonce missing'}
        return {'decision':'REQUIRE_APPROVAL','reason':'modifying a managed record requires human review'}
    def propose(self,record_id,field,new_value,expected_version,reason,tool=ALLOWED_TOOL,ttl_seconds=600):
        if type(ttl_seconds) is not int or not 1<=ttl_seconds<=3600:raise GateError('invalid ttl')
        contract={'tool':tool,'record_id':record_id,'field':field,'new_value':new_value,
            'expected_version':expected_version,'reason':reason,'risk':'high','nonce':str(uuid4())}
        decision=self.policy(contract)
        with self._db() as c:
            c.execute('BEGIN IMMEDIATE')
            self._assert_audit_intact(c)
            record=c.execute('SELECT version FROM managed_records WHERE record_id=?',(record_id,)).fetchone()
            if decision['decision']!='DENY' and (not record or record['version']!=expected_version):
                decision={'decision':'DENY','reason':'stale record version'}
            aid=str(uuid4());h=digest(contract);expires=self.clock()+ttl_seconds
            state='denied' if decision['decision']=='DENY' else 'pending_approval'
            c.execute('INSERT INTO managed_actions(action_id,contract,contract_hash,state,reason,expires) VALUES(?,?,?,?,?,?)',
                (aid,canonical(contract),h,state,decision['reason'],expires))
            self._event(c,aid,'proposed',{'contract_hash':h,'decision':decision['decision'],'reason':decision['reason']})
            c.execute('COMMIT')
        return {'action_id':aid,'contract':contract,'contract_hash':h,'state':state,'policy':decision,'expires_at':expires,'external_effect':False}
    def approve(self,action_id,contract_hash,token,reviewer='demo-reviewer'):
        configured=os.getenv('COAI_DEMO_APPROVER_TOKEN','')
        if not configured or not isinstance(token,str) or not hmac.compare_digest(configured,token):
            raise GateError('invalid reviewer credential')
        if not isinstance(reviewer,str) or not 1<=len(reviewer)<=80:raise GateError('invalid reviewer')
        with self._db() as c:
            c.execute('BEGIN IMMEDIATE');self._assert_audit_intact(c);row=self._row(c,action_id)
            if row['state']!='pending_approval':raise GateError('action is not pending')
            if self.clock()>=row['expires']:raise GateError('approval expired')
            if not isinstance(contract_hash,str) or not hmac.compare_digest(row['contract_hash'],contract_hash):
                raise GateError('approval action hash mismatch')
            if digest(json.loads(row['contract']))!=row['contract_hash']:raise GateError('stored contract tampered')
            c.execute('UPDATE managed_actions SET state=?,approved_hash=?,approved_by=? WHERE action_id=?',
                ('approved',contract_hash,reviewer,action_id))
            self._event(c,action_id,'approved',{'contract_hash':contract_hash,'reviewer':reviewer})
            c.execute('COMMIT')
        return {'action_id':action_id,'state':'approved','approved_hash':contract_hash,'reviewer':reviewer}
    def execute(self,action_id,contract_hash):
        with self._db() as c:
            c.execute('BEGIN IMMEDIATE');self._assert_audit_intact(c);row=self._row(c,action_id)
            if row['state']!='approved':raise GateError('not approved or already executed')
            if self.clock()>=row['expires']:raise GateError('authorization expired')
            if not isinstance(contract_hash,str) or not hmac.compare_digest(row['contract_hash'],contract_hash):
                raise GateError('execution hash mismatch')
            if row['approved_hash']!=row['contract_hash']:raise GateError('approval binding mismatch')
            contract=json.loads(row['contract'])
            if digest(contract)!=row['contract_hash']:raise GateError('contract changed after approval')
            decision=self.policy(contract)
            if decision['decision']!='REQUIRE_APPROVAL':raise GateError('policy denied at execution')
            record=c.execute('SELECT * FROM managed_records WHERE record_id=?',(contract['record_id'],)).fetchone()
            if not record or record['version']!=contract['expected_version']:raise GateError('stale record version')
            if c.execute('SELECT 1 FROM managed_effects WHERE action_id=?',(action_id,)).fetchone():raise GateError('replay')
            receipt={'receipt_id':str(uuid4()),'action_id':action_id,'contract_hash':contract_hash,
                'status':'sandbox_updated','external_effect':False,'record_id':contract['record_id'],
                'before':{'version':record['version'],'follow_up_status':record['status']},
                'after':{'version':record['version']+1,'follow_up_status':contract['new_value']},
                'approved_by_label':row['approved_by']}
            c.execute('UPDATE managed_records SET status=?,version=? WHERE record_id=?',
                (contract['new_value'],record['version']+1,contract['record_id']))
            c.execute('INSERT INTO managed_effects VALUES (?,?)',(action_id,canonical(receipt)))
            c.execute('UPDATE managed_actions SET state=?,receipt=? WHERE action_id=?',('completed',canonical(receipt),action_id))
            self._event(c,action_id,'executed',{'receipt_id':receipt['receipt_id'],'contract_hash':contract_hash,'after':receipt['after']})
            c.execute('COMMIT')
        return receipt
    def status(self,action_id):
        with self._db() as c:
            row=self._row(c,action_id)
            return {'action_id':action_id,'state':row['state'],'contract_hash':row['contract_hash'],
                    'policy_reason':row['reason'],'approved_by_label':row['approved_by'],
                    'receipt':json.loads(row['receipt']) if row['receipt'] else None}
    def review_detail(self, action_id):
        # Read-only display; never disclose any reviewer credential.
        with self._db() as c:
            row=self._row(c,action_id)
            contract=json.loads(row['contract'])
            actual_hash=digest(contract)
            return {'action_id':action_id,'contract':contract,
                    'contract_hash':row['contract_hash'],
                    'contract_integrity':actual_hash==row['contract_hash'],
                    'state':row['state'],'policy_reason':row['reason'],
                    'expires_at':row['expires'],'approved_by_label':row['approved_by'],
                    'receipt':json.loads(row['receipt']) if row['receipt'] else None}

    def audit_timeline(self, action_id, limit=100):
        """Read-only per-action events with hash verification over the ENTIRE global chain.

        The returned events are filtered only after verifying the full chain. This
        prevents a forged or removed event elsewhere in the ledger from being
        silently presented as a valid proof for this action.
        """
        if not isinstance(action_id, str) or not 1 <= len(action_id) <= 100:
            raise GateError('invalid action ID')
        if type(limit) is not int or not 1 <= limit <= 100:
            raise GateError('invalid timeline limit')
        with self._db() as c:
            self._row(c, action_id)
            rows=c.execute('SELECT * FROM managed_events ORDER BY seq').fetchall()
        prev=GENESIS
        expected=1
        filtered=[]
        verified=True
        for row in rows:
            try:
                payload=json.loads(row['payload'])
                body={'seq':expected,'action_id':row['action_id'],
                      'kind':row['kind'],'payload':payload,'prev_hash':prev}
                if row['seq'] != expected or row['prev_hash'] != prev or digest(body) != row['hash']:
                    verified=False
                    break
            except (TypeError,ValueError,KeyError):
                verified=False
                break
            if row['action_id']==action_id:
                filtered.append({'seq':expected,'kind':row['kind'],
                                 'payload':payload,'hash':row['hash'],'prev_hash':prev})
            prev=row['hash']
            expected+=1
        # No partial events are published as a verified timeline if any link fails.
        if not verified:
            return {'action_id':action_id,'chain_valid':False,'events':[],
                    'events_checked':expected-1,'warning':'hash-chain mismatch; display suppressed'}
        return {'action_id':action_id,'chain_valid':True,
                'events':filtered[-limit:],'events_checked':len(rows),
                'head':prev,'warning':'SQLite chain is not externally anchored or tamper-proof'}

    def review_queue(self, limit=30):
        with self._db() as c:
            rows=c.execute('SELECT action_id FROM managed_actions ORDER BY rowid DESC LIMIT ?', (limit,)).fetchall()
        return [self.review_detail(r['action_id']) for r in rows]

    def record(self):
        with self._db() as c:
            r=c.execute('SELECT * FROM managed_records WHERE record_id=?',('DEMO-CARE-001',)).fetchone()
            return dict(r)
    def verify(self):
        with self._db() as c:
            prev=GENESIS;seq=0
            for r in c.execute('SELECT * FROM managed_events ORDER BY seq'):
                seq+=1
                payload=json.loads(r['payload'])
                body={'seq':seq,'action_id':r['action_id'],'kind':r['kind'],'payload':payload,'prev_hash':prev}
                if r['seq']!=seq or r['prev_hash']!=prev or digest(body)!=r['hash']:
                    return {'valid':False,'events_checked':seq-1,'mode':'sqlite_hash_chain_demo'}
                prev=r['hash']
            return {'valid':True,'events_checked':seq,'head':prev,'mode':'sqlite_hash_chain_demo',
                'warning':'not tamper-proof against DB administrator; no external immutable anchor'}
