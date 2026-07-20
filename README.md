# Meta Business Agent — Dify Tool Plugin

Configure and operate a **Meta Business Agent** (WhatsApp Business Platform, API v2) from Dify:
skills, business info, FAQ, settings, agent test, and thread control.

> **Experimental / unverified.** The Meta Business Agent API is capability- and region/vertical-gated
> by Meta (`bizai_wa_enterprise_api_3p_access`). This plugin mirrors a production client
> (ezchat) and the official Meta docs but has **not** been verified end-to-end against the live API.

## Credentials
- **Access Token** — Meta system-user token (scopes: `business_management`,
  `whatsapp_business_management`, `whatsapp_business_messaging`).
- **WhatsApp Phone Number ID** — addresses every API call.
- **API Version** — `2.0.0` (default).
- **Base URL** — advanced/testing override; defaults to `https://api.facebook.com`.

## Tools
`check_eligibility`, `start_onboarding`, `list_skills`, `create_skill`, `update_skill`,
`delete_skill`, `get_business_info`, `update_business_info`, `create_faq`, `get_settings`,
`update_settings`, `run_agent_test`, `release_thread_control`.

## Development
```bash
uv sync                      # or: pip install -e .
uv run pytest -q             # tests the pure core/
cp .env.example .env         # fill REMOTE_INSTALL_* from your Dify Plugins page
python -m main               # remote-debug against a Dify instance
```

## Packaging
```bash
dify plugin package ./dify-meta-business-agent   # from the parent dir -> .difypkg
```

## Source & marketplace
- Source repository: https://github.com/Luccas-carvalho13/dify-meta-business-agent
- Submitted to the Dify Marketplace via `langgenius/dify-plugins`.
- Privacy policy: [PRIVACY.md](PRIVACY.md)
