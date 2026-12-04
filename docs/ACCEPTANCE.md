# Build 01 acceptance and evidence matrix
| Requirement | Test/command | Expected | Status |
|---|---|---|---|
| Python import and unit checks | `py -3 -m unittest discover -s tests -v` | 10 passing tests | run locally to verify |
| Local HTTP alive | `Invoke-RestMethod http://127.0.0.1:8765/health` | `status=ok` | run locally |
| Request create | POST `/requests` | pending approval | implemented |
| Authorization gate | wrong `actor` | HTTP 400; no execution | implemented synthetic identity only |
| Duplicate approval | approve twice | HTTP 400 | implemented |
| Tamper check | test tamper | `verify_chain == False` | unit coverage |
| Real authentication | security tests | strict identity | NOT BUILT |
| Real MCP integration | tool conformance | safe real integration | NOT BUILT |
| Persistent receipt | restart and query | event retained | NOT BUILT |
| Kiro real usage | commit `.kiro` + evidence | specs/hooks actually used | NOT VERIFIED |
| Public repo and deployment | URLs | accessible | NOT DONE |

**Do not confuse synthetic local tests with production-readiness or official contest qualification.**
