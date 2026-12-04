"""Synthetic local-only trusted execution slice. SQLite coordinates separate MCP/HTTP processes.
NOT production authentication, immutability, or a real-world effect gateway.
"""
import hashlib
import hmac
import json
import os
import sqlite3
import time
from pathlib import Path
from contextlib import contextmanager
from uuid import uuid4

ALLOWED_TOOL = 'sandbox.record_observation'
GENESIS = '0' * 64

class GateError(ValueError):
    pass

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def digest(obj):
    return hashlib.sha256(canonical(obj).encode('utf-8')).hexdigest()

class TrustedSlice:
    def __init__(self, db_path=None, clock=None):
        path = db_path or os.getenv('COAI_TRUSTED_DB', '.coai-local/trusted.sqlite3')
        self.db_path = str(path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.clock = clock or time.time
        with self._db() as con:
            con.executescript('''
                CREATE TABLE IF NOT EXISTS actions(
                  id TEXT PRIMARY KEY, contract TEXT NOT NULL, contract_hash TEXT NOT NULL,
                  state TEXT NOT NULL, created REAL NOT NULL, expires REAL NOT NULL,
                  approved_hash TEXT, approved_by TEXT, result TEXT);
                CREATE TABLE IF NOT EXISTS events(
                  seq INTEGER PRIMARY KEY AUTOINCREMENT, action_id TEXT NOT NULL,
                  kind TEXT NOT NULL, payload TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS effects(action_id TEXT PRIMARY KEY, receipt TEXT NOT NULL);
            ''')

    @contextmanager
    def _db(self):
        con = sqlite3.connect(self.db_path, timeout=10, isolation_level=None)
        try:
            con.row_factory = sqlite3.Row
            con.execute('PRAGMA busy_timeout=10000')
            yield con
            if con.in_transaction: con.commit()
        except Exception:
            if con.in_transaction: con.rollback()
            raise
        finally:
            con.close()

    def _event(self, con, action_id, kind, payload):
        row=con.execute('SELECT seq, hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        seq=(row['seq'] if row else 0)+1
        prev=row['hash'] if row else GENESIS
        body={'seq':seq, 'action_id':action_id, 'kind':kind, 'payload':payload,'prev_hash':prev}
        h=digest(body)
        con.execute('INSERT INTO events(seq,action_id,kind,payload,prev_hash,hash) VALUES (?,?,?,?,?,?)',
                    (seq,action_id,kind,canonical(payload),prev,h))
        return h

    def _row(self, con, action_id):
        row=con.execute('SELECT * FROM actions WHERE id=?',(action_id,)).fetchone()
        if row is None: raise GateError('unknown action')
        return row

    def propose(self, pet, observation, risk='high', ttl_seconds=600):
        if not isinstance(pet,str) or not 1<=len(pet.strip())<=100:raise GateError('invalid pet')
        if not isinstance(observation,str) or not 1<=len(observation.strip())<=500:raise GateError('invalid observation')
        if risk not in ('low','high'): raise GateError('invalid risk')
        if type(ttl_seconds) is not int or not 1<=ttl_seconds<=3600:raise GateError('invalid TTL')
        contract={'tool':ALLOWED_TOOL,'args':{'pet':pet.strip(),'observation':observation.strip()},'risk':risk,'version':1}
        now=float(self.clock()); action_id=str(uuid4()); contract_hash=digest(contract)
        with self._db() as con:
            con.execute('BEGIN IMMEDIATE')
            con.execute('INSERT INTO actions(id,contract,contract_hash,state,created,expires) VALUES(?,?,?,?,?,?)',
                        (action_id,canonical(contract),contract_hash,'pending_approval',now,now+ttl_seconds))
            self._event(con,action_id,'proposed',{'contract_hash':contract_hash,'risk':risk})
            con.execute('COMMIT')
        return {'id':action_id,'state':'pending_approval','contract':contract,'contract_hash':contract_hash,'expires_at':now+ttl_seconds,'external_effect':False}

    def approve(self, action_id, contract_hash, token, approver='local-reviewer'):
        configured=os.getenv('COAI_DEMO_APPROVER_TOKEN','')
        if not configured or not isinstance(token,str) or not hmac.compare_digest(token,configured):
            raise GateError('approval credential missing or invalid')
        if not isinstance(approver,str) or not 1<=len(approver)<=80:raise GateError('invalid approver')
        with self._db() as con:
            con.execute('BEGIN IMMEDIATE')
            row=self._row(con,action_id)
            if row['state']!='pending_approval': raise GateError('not pending')
            if self.clock()>=row['expires']:raise GateError('expired action')
            if not isinstance(contract_hash,str) or not hmac.compare_digest(contract_hash,row['contract_hash']):
                raise GateError('contract hash mismatch')
            con.execute('UPDATE actions SET state=?,approved_hash=?,approved_by=? WHERE id=?',
                        ('approved',row['contract_hash'],approver,action_id))
            self._event(con,action_id,'approved',{'contract_hash':row['contract_hash'],'approver':approver})
            con.execute('COMMIT')
        return {'id':action_id,'state':'approved','contract_hash':contract_hash,'external_effect':False}

    def reject(self, action_id, token):
        configured=os.getenv('COAI_DEMO_APPROVER_TOKEN','')
        if not configured or not isinstance(token,str) or not hmac.compare_digest(token,configured):raise GateError('approval credential missing or invalid')
        with self._db() as con:
            con.execute('BEGIN IMMEDIATE'); row=self._row(con,action_id)
            if row['state']!='pending_approval':raise GateError('not pending')
            con.execute('UPDATE actions SET state=? WHERE id=?',('rejected',action_id))
            self._event(con,action_id,'rejected',{})
            con.execute('COMMIT')
        return {'id':action_id,'state':'rejected'}

    def execute(self, action_id, contract_hash):
        if not isinstance(contract_hash,str):raise GateError('contract hash required')
        with self._db() as con:
            con.execute('BEGIN IMMEDIATE'); row=self._row(con,action_id)
            if row['state']!='approved':raise GateError('not approved or already executed')
            if self.clock()>=row['expires']:raise GateError('expired approval')
            contract=json.loads(row['contract'])
            if (not hmac.compare_digest(contract_hash,row['contract_hash']) or
                not hmac.compare_digest(digest(contract),row['contract_hash']) or
                row['approved_hash']!=row['contract_hash']):
                raise GateError('contract not bound to approval')
            if contract.get('tool')!=ALLOWED_TOOL:raise GateError('tool denied')
            if con.execute('SELECT 1 FROM effects WHERE action_id=?',(action_id,)).fetchone():raise GateError('replay detected')
            receipt={'receipt_id':str(uuid4()),'action_id':action_id,'contract_hash':row['contract_hash'],
                'tool':ALLOWED_TOOL,'status':'sandbox_recorded','external_effect':False,'pet':contract['args']['pet']}
            con.execute('INSERT INTO effects(action_id,receipt) VALUES(?,?)',(action_id,canonical(receipt)))
            con.execute('UPDATE actions SET state=?,result=? WHERE id=?',('completed',canonical(receipt),action_id))
            self._event(con,action_id,'sandbox_executed',{'receipt_id':receipt['receipt_id'],'contract_hash':row['contract_hash']})
            con.execute('COMMIT')
        return receipt

    def get(self, action_id):
        with self._db() as con:
            row=self._row(con,action_id)
            return {'id':row['id'],'contract':json.loads(row['contract']),'contract_hash':row['contract_hash'],
                    'state':row['state'],'approved_by':row['approved_by'],
                    'receipt':json.loads(row['result']) if row['result'] else None}

    def verify(self):
        with self._db() as con:
            prev=GENESIS; expected=1
            for r in con.execute('SELECT * FROM events ORDER BY seq'):
                payload=json.loads(r['payload'])
                body={'seq':r['seq'],'action_id':r['action_id'],'kind':r['kind'],'payload':payload,'prev_hash':r['prev_hash']}
                if r['seq']!=expected or r['prev_hash']!=prev or r['hash']!=digest(body):
                    return {'valid':False,'events_checked':expected-1,'mode':'local_sqlite_hash_chain'}
                prev=r['hash'];expected+=1
            return {'valid':True,'events_checked':expected-1,'head':prev,'mode':'local_sqlite_hash_chain',
                    'warning':'DB administrator can rewrite records and hashes; not immutable'}
