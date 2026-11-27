# FlagPilot starter

A small, approval-first AI assistant for Flagsmith Management API operations.

## 1. Configure secrets

Copy `.env.example` to `.env` and fill in:
- a newly rotated Flagsmith organisation Management API token
- your numeric Flagsmith project ID
- your Groq API key

Never commit `.env`. Do not put the Management API token in frontend code.

## 2. Install and test

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python discover_project_id.py\n# Put the printed numeric ID into FLAGSMITH_PROJECT_ID in .env\npython test_management_api.py
```

## 3. Run the API

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## 4. Try it

POST `/agent/propose`:

```json
{"request":"List the feature flags in my project"}
```

Or:

```json
{"request":"Create a feature flag called ai_chatbot_enabled with description AI chatbot access"}
```

For a tool proposal, copy `proposal_id` and POST `/agent/approve/{proposal_id}` to execute it.

GET `/flags` lists current features.

## Scope and safety

This starter implements listing, creating, and editing feature metadata. It deliberately does not implement percentage rollouts, environment-specific enable/disable, identity overrides, or experiments yet. Those require additional endpoint/payload validation against the live Flagsmith API schema and a more complete approval policy.

The pending proposal store is in-memory and intended only for local hackathon development. Add persistent storage, authentication, audit logging, and stricter validation before deployment.
