"""Localhost-only reviewer UI. Demo token != verified human identity.
Never serve this UI publicly. No production records or external effects.
"""
import html
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from aaf.managed_record import ManagedRecordFirewall
from aaf.trusted import GateError


def esc(value):
    return html.escape(str(value), quote=True)


def screen(title, body):
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{esc(title)} · CorWeen AI</title>"
            "<style>body{font-family:system-ui;background:#0e1726;color:#e6ecf6;max-width:820px;margin:3rem auto;padding:0 1rem}"
            "section{background:#18283a;padding:1.4rem;border-radius:12px;margin:1rem 0}"
            "a{color:#91d2d0}code{word-break:break-all}label{display:block;margin:1rem 0}"
            "input,select{padding:.7rem;width:95%;background:#0e1726;color:#fff;border:1px solid #7994a6;border-radius:6px}"
            "button{background:#a3e2d0;color:#102031;border:0;padding:.75rem 1.2rem;border-radius:6px;font-weight:700;cursor:pointer}"
            "small{color:#c2ccd4}</style></head><body>"
            "<h1>CorWeen AI · Trusted Agent Execution Lab</h1>"
            "<p><strong>LOCAL SANDBOX ONLY</strong> · Demo shared token is not verified human identity.</p>"
            + body + "</body></html>")


class ReviewerHandler(BaseHTTPRequestHandler):
    firewall_factory=ManagedRecordFirewall
    def log_message(self, format, *args):
        # Avoid logging request bodies, tokens, and query strings.
        return
    def _valid_host(self):
        host=self.headers.get('Host','')
        return host in ('127.0.0.1', 'localhost',f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}')
    def _send(self,status,html_text):
        payload=html_text.encode('utf-8')
        self.send_response(status)
        for k,v in {
            'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store',
            'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
            'Referrer-Policy':'no-referrer',
            'Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
            'Content-Length':str(len(payload)),
        }.items():self.send_header(k,v)
        self.end_headers();self.wfile.write(payload)
    def _error(self,status,message):
        self._send(status,screen('Request blocked',f'<section><strong>{esc(message)}</strong></section><p><a href="/">Back to queue</a></p>'))
    def do_GET(self):
        if not self._valid_host():return self._error(403,'Host not allowed')
        u=urlparse(self.path)
        if u.path not in ('/','/review','/timeline','/lab'):return self._error(404,'Not found')
        firewall=self.firewall_factory()
        if u.path=='/lab':
            record=firewall.record()
            options=''.join(f'<option value="{esc(v)}">{esc(v)}</option>' for v in ('scheduled','closed','needs_review'))
            body=(f'<p><a href="/">← Action queue</a></p><section><h2>Agent action playground</h2>'
                  '<p>1. Propose an action. 2. Try executing before approval (blocked). '
                  '3. Approve the exact action using the separate Reviewer. '
                  '4. Execute once. 5. Replay (blocked).</p>'
                  f'<p>Synthetic record: <code>{esc(record["record_id"])}</code> · '
                  f'version <code>{esc(record["version"])}</code> · '
                  f'status <code>{esc(record["status"])}</code></p>'
                  '<form method="post" action="/lab/propose">'
                  f'<label>Requested status<select name="new_value" required>{options}</select></label>'
                  '<label>Reason<input name="reason" required maxlength="300" '
                  'value="Synthetic follow-up status update for judge demonstration"></label>'
                  '<button type="submit">Propose a high-risk action</button></form></section>'
                  '<section><strong>Demo boundary:</strong> sandbox-only, local shared-token approval; '
                  'no external effects and no verified reviewer identity.</section>')
            return self._send(200,screen('Judge lab',body))
        if u.path=='/':
            items=firewall.review_queue()
            lines=[]
            for item in items:
                lines.append(f'<li><a href="/review?action_id={esc(item["action_id"])}">{esc(item["action_id"])}</a> — {esc(item["state"])}</li>')
            return self._send(200,screen('Queue','<p><a href="/lab">Open the end-to-end Judge Lab</a></p><section><h2>Recent synthetic actions</h2><ul>'+''.join(lines)+'</ul></section>'))
        # keep_blank_values so an explicit empty kind ('kind=') is rejected, not silently ignored
        qs=parse_qs(u.query,keep_blank_values=True)
        aid=qs.get('action_id',[''])[0]
        if not aid or len(aid)>100:return self._error(400,'Invalid action ID')
        if u.path=='/timeline':
            ALLOWED_KINDS=('proposed','approved','executed')
            kind=None
            if 'kind' in qs:
                values=qs.get('kind',[])
                if len(values)!=1:
                    # repeated parameter (e.g. kind=approved&kind=executed) is ambiguous
                    return self._error(400,'Duplicate kind parameter; only one filter value is allowed')
                kind=values[0]
                if kind not in ALLOWED_KINDS:
                    return self._error(400,'Invalid kind filter; must be proposed, approved, or executed')
            # Full global hash-chain validation always runs before any filtering;
            # no kind value (valid or invalid) can bypass this integrity gate.
            try:timeline=firewall.audit_timeline(aid)
            except GateError:return self._error(404,'Unknown action')
            if not timeline['chain_valid']:
                return self._send(409,screen('Audit integrity failed',
                    '<section><h2>Audit chain invalid</h2><p>Timeline withheld because a ledger integrity mismatch was detected.</p></section>'))
            events=timeline['events']
            if kind is not None:
                events=[ev for ev in events if ev['kind']==kind]
            rows=[]
            for ev in events:
                details=''.join(f'<li><strong>{esc(k)}:</strong> <code>{esc(v)}</code></li>'
                                for k,v in ev['payload'].items())
                rows.append(f'<li><h3>{esc(ev["kind"])} · event {ev["seq"]}</h3>'
                            f'<ul>{details}</ul><small>SHA-256 event hash: <code>{esc(ev["hash"])}</code></small></li>')
            if not rows:
                rows=['<li><p><em>No matching events for this filter. <a href="/timeline?action_id='
                      f'{esc(aid)}">View all events</a>.</em></p></li>']
            filter_links=[f'<a href="/timeline?action_id={esc(aid)}&kind={k}">{k}</a>'
                          for k in ALLOWED_KINDS]
            all_link=f'<a href="/timeline?action_id={esc(aid)}">all</a>'
            selected_note=(f'<p>Filter: <strong>{esc(kind)}</strong></p>' if kind is not None
                           else '<p>Filter: <strong>all events</strong></p>')
            body=(f'<p><a href="/review?action_id={esc(aid)}">← Action review</a></p>'
                  f'<section><h2>Approval Audit Timeline</h2><p>Action: <code>{esc(aid)}</code></p>'
                  '<p><strong>Ledger chain check:</strong> VALID (local hash consistency only)</p>'
                  f'{selected_note}<p>Filter by event kind: {"".join(filter_links)} · {all_link}</p>'
                  '<ol>'+''.join(rows)+'</ol>'
                  f'<p><small>{esc(timeline["warning"])}</small></p></section>')
            return self._send(200,screen('Timeline',body))
        try:item=firewall.review_detail(aid)
        except GateError:return self._error(404,'Unknown action')
        c=item['contract'];ok=item['contract_integrity']
        facts=''.join(f'<p><strong>{esc(k)}:</strong> <code>{esc(v)}</code></p>' for k,v in c.items())
        form=''
        if item['state']=='pending_approval' and ok:
            form=(f'<form method="post" action="/approve">'
                  f'<input type="hidden" name="action_id" value="{esc(aid)}">'
                  f'<input type="hidden" name="contract_hash" value="{esc(item["contract_hash"])}">'
                  '<label>Demo reviewer token (not stored in browser JS)<input name="token" type="password" autocomplete="off" required maxlength="256"></label>'
                  '<label>Type APPROVE EXACT ACTION to confirm<input name="confirmation" autocomplete="off" required></label>'
                  '<button type="submit">Approve exact action</button></form>')
        else:form='<p>Approval unavailable for this action state or digest.</p>'
        body=(f'<p><a href="/">← Queue</a></p><section><h2>Action Review</h2>'
              f'<p><strong>State:</strong> {esc(item["state"])}</p>'
              f'<p><strong>Policy:</strong> {esc(item["policy_reason"])}</p>'
              f'<p><strong>Contract integrity:</strong> {"MATCH" if ok else "MISMATCH — BLOCK"}</p>'
              f'<p><strong>SHA-256:</strong> <code>{esc(item["contract_hash"])}</code></p>'
              f'<p><strong>Expires:</strong> {esc(item["expires_at"])}</p>'
              f'<p><a href="/timeline?action_id={esc(aid)}">View approval audit timeline</a></p>{facts}{form}</section>'
              '<small>After approval, execution must be explicitly requested. Approval does not execute.</small>')
        if item['state'] in ('pending_approval','approved','completed'):
            post_form=(f'<section><h2>Judge Lab — execution gate</h2>'
                       f'<form method="post" action="/lab/execute">'
                       f'<input type="hidden" name="action_id" value="{esc(aid)}">'
                       f'<input type="hidden" name="contract_hash" value="{esc(item["contract_hash"])}">'
                       '<button type="submit">Execute or test replay (sandbox only)</button>'
                       '</form><p>Before approval: blocked. After approval: permitted once. '
                       'Second execution: blocked.</p></section>')
            body += post_form
        return self._send(200,screen('Review',body))
    def do_POST(self):
        if not self._valid_host():return self._error(403,'Host not allowed')
        route=urlparse(self.path).path
        if route not in ('/approve','/lab/propose','/lab/execute'):return self._error(404,'Not found')
        origin=self.headers.get('Origin','')
        expected=f'http://127.0.0.1:{self.server.server_port}'
        allowed=(expected,f'http://localhost:{self.server.server_port}')
        if origin not in allowed:return self._error(403,'Origin validation failed')
        if not self.headers.get('Content-Type','').lower().startswith('application/x-www-form-urlencoded'):
            return self._error(415,'Form content type required')
        try:length=int(self.headers.get('Content-Length','0'))
        except ValueError:return self._error(400,'Invalid body length')
        if not 1<=length<=2048:return self._error(413,'Invalid form size')
        try:
            data=parse_qs(self.rfile.read(length).decode('utf-8'),strict_parsing=True)
            field=lambda k: data[k][0] if len(data.get(k,[]))==1 else None
            if route=='/lab/propose':
                value,reason=field('new_value'),field('reason')
                if not isinstance(value,str) or not isinstance(reason,str):
                    return self._error(400,'Invalid proposal')
                firewall=self.firewall_factory()
                rec=firewall.record()
                proposal=firewall.propose(rec['record_id'],'follow_up_status',value,rec['version'],reason)
                aid=proposal['action_id']
                body=(f'<section><h2>Action proposed — NOT EXECUTED</h2>'
                      f'<p>Policy: <code>{esc(proposal["policy"]["decision"])}</code></p>'
                      f'<p>Action: <code>{esc(aid)}</code></p>'
                      f'<p>SHA-256: <code>{esc(proposal["contract_hash"])}</code></p>'
                      f'<p><a href="/review?action_id={esc(aid)}">Review / test blocking / approve</a></p>'
                      f'<p><a href="/timeline?action_id={esc(aid)}">Inspect audit timeline</a></p></section>')
                return self._send(200,screen('Proposed',body))
            if route=='/lab/execute':
                aid,hash_value=field('action_id'),field('contract_hash')
                if not isinstance(aid,str) or not 1<=len(aid)<=100 or not isinstance(hash_value,str) or len(hash_value)!=64:
                    return self._error(400,'Invalid execution binding')
                try:
                    receipt=self.firewall_factory().execute(aid,hash_value)
                except GateError:
                    body=(f'<section><h2>BLOCKED — policy/approval/replay gate</h2>'
                          '<p>No new execution occurred for this request.</p>'
                          f'<p><a href="/review?action_id={esc(aid)}">Review state and retry after approval</a></p>'
                          f'<p><a href="/timeline?action_id={esc(aid)}">View audit timeline</a></p></section>')
                    return self._send(409,screen('Execution blocked',body))
                body=(f'<section><h2>EXECUTED ONCE — synthetic sandbox</h2>'
                      f'<p>Receipt: <code>{esc(receipt["receipt_id"])}</code></p>'
                      f'<p>Before: <code>{esc(receipt["before"])}</code></p>'
                      f'<p>After: <code>{esc(receipt["after"])}</code></p>'
                      f'<p><a href="/review?action_id={esc(aid)}">Attempt replay (must block)</a></p>'
                      f'<p><a href="/timeline?action_id={esc(aid)}">Review audit</a></p></section>')
                return self._send(200,screen('Executed',body))
            aid,hash_value,token,confirm=[field(k) for k in ('action_id','contract_hash','token','confirmation')]
            if confirm!='APPROVE EXACT ACTION':return self._error(400,'Explicit confirmation required')
            if not isinstance(aid,str) or len(aid)>100 or not isinstance(hash_value,str) or len(hash_value)!=64:
                return self._error(400,'Invalid action binding')
            self.firewall_factory().approve(aid,hash_value,token)
            # Token is deliberately absent from page and URL.
            return self._send(200,screen('Approved',f'<section><h2>Approved — not executed</h2><p>Action: <code>{esc(aid)}</code></p><p>SHA-256: <code>{esc(hash_value)}</code></p></section><a href="/">Back to queue</a>'))
        except (ValueError,UnicodeDecodeError,KeyError,GateError):
            return self._error(400,'Approval rejected; credentials, state, or contract mismatch')


def main():
    host='127.0.0.1';port=int(os.getenv('COAI_REVIEWER_PORT','8766'))
    print(f'CoAi reviewer (local only): http://{host}:{port}/',flush=True)
    ThreadingHTTPServer((host,port),ReviewerHandler).serve_forever()

if __name__=='__main__':main()
