# Security Policy

## 1. Safety & Operational Architecture
Alpha Trading 305 is built with multi-layered safety guardrails:
- **No Direct Broker Execution for AI**: AI models act as advisors and researchers only. Order decisions must pass through human confirmation and the deterministic Python Risk Engine.
- **Paper Trading by Default**: `ENABLE_LIVE_EXECUTION=false` is enforced at the configuration and engine level.
- **Zero Withdrawal Functionality**: This codebase contains no API endpoints or broker methods capable of initiating external fund transfers or withdrawals.
- **Encrypted Secret Storage**: All credentials entered via the Connections/Credentials UI are encrypted with AES-256-GCM using keys derived from environment secret keys. Raw secrets are never stored in database tables or logs.

## 2. Reporting a Vulnerability
If you discover a security vulnerability, prompt-injection vector, credential exposure risk, or risk engine bypass:
1. Do **NOT** file a public issue.
2. Contact the security maintainers directly at: `security@alpha-trading-305.internal`
3. Provide detailed steps to reproduce the vulnerability.
4. The maintainers will respond within 24 hours with an assessment and remediation timeline.

## 3. Secret Handling Guidelines for Contributors
- Never commit `.env` files, API keys, private keys, session tokens, or broker passwords.
- Always use the `core/security/vault.py` encryption abstraction when handling sensitive user tokens.
- Keep test credentials restricted to mock values (e.g. `sk-mock-openai-key-0000`).
