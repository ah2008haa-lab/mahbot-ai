# MahBot AI — Facebook Messenger starter

A small Python/FastAPI webhook that receives Facebook Page Messenger messages, asks an OpenAI-compatible chat model for a reply, and sends the reply back through Meta Graph API.

## Important
- This is starter source code, not a ready-connected bot. It will not work until you create/configure a Meta app, obtain the correct Page access token and permissions, configure a public HTTPS webhook, and complete Meta's required setup/review for the intended use.
- The model endpoint may cost money. A free tier, if available, depends on the provider and can change. The code itself is free/open source.
- Do not share Page access tokens or API keys. Keep them in environment variables, never in source code or screenshots.
- Use only with pages you own or are authorized to manage, and follow Meta Platform Terms and messaging policies.
- This starter is single-page/single-business. Before selling it to multiple shops, add tenant isolation, per-page token storage, admin authentication, usage limits, logging/privacy controls, and secure secret management.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
# Set environment variables from .env using your preferred secret manager or shell.
uvicorn app:app --reload --port 8000
```

For Meta webhook callbacks, the server must be reachable over public HTTPS. A local server alone is not enough.

## Webhook configuration

- Callback URL: `https://YOUR-DOMAIN/webhook`
- Verify token: the same value as `META_VERIFY_TOKEN`
- Subscribe the Page to the `messages` webhook field and grant the required Messenger permissions.
- Configure the Page access token as `META_PAGE_ACCESS_TOKEN`.

Exact permissions, app mode, review requirements, and supported Graph API version should be checked in current Meta for Developers documentation before deployment.

## Health check

`GET /health` returns a basic status. Do not expose operational diagnostics publicly in a production deployment.
