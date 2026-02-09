# Nandi

Nandi is a local **agent_proxy** that intercepts OpenAI-compatible LLM calls and adds:
- audit logging (SQLite in MVP)
- optional redaction
- optional policy enforcement (allow/deny)

## MVP scope
- `POST /v1/chat/completions` only
- no streaming
- SQLite sink

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
# edit .env (UPSTREAM_BASE_URL, keys, etc.)
nandi
