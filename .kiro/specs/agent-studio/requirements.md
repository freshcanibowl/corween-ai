# CoAi Agent Studio — Requirements (Build 04)

1. The studio MUST run on 127.0.0.1 and MUST use synthetic data only.
2. A user MUST be able to create an action request, approve or reject it, and view the outcome.
3. Execution MUST require approval. All tools MUST be deterministic mocks with `external_effect=false`.
4. The user MUST be able to inspect and verify the local audit chain.
5. The interface MUST not expose production credentials or contact external services.
6. Existing Build 01–03 tests MUST continue passing.
7. The UI MUST explicitly disclose that this is not authentication, durable storage, or a medical recommendation service.
