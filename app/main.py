from uuid import uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.agent import propose_action
from app.tools.flagsmith_tools import list_features, create_feature, update_feature
from app.flagsmith_client import FlagsmithAPIError

app = FastAPI(title="FlagPilot API", version="0.1.0")

# Demo-only pending store. Use a persistent database before multi-user deployment.
PENDING: dict[str, dict] = {}

class ProposeRequest(BaseModel):
    request: str = Field(min_length=3, max_length=1500)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/flags")
def get_flags():
    try:
        return list_features()
    except FlagsmithAPIError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

@app.post("/agent/propose")
def agent_propose(body: ProposeRequest):
    try:
        proposal = propose_action(body.request)
        if proposal["kind"] == "tool_proposal":
            proposal_id = str(uuid4())
            PENDING[proposal_id] = proposal
            proposal["proposal_id"] = proposal_id
        return proposal
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))

@app.post("/agent/approve/{proposal_id}")
def approve_proposal(proposal_id: str):
    proposal = PENDING.pop(proposal_id, None)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found or already used.")

    name = proposal["tool_name"]
    args = proposal["arguments"]
    try:
        if name == "list_features":
            result = list_features()
        elif name == "create_feature":
            result = create_feature(**args)
        elif name == "update_feature":
            result = update_feature(**args)
        else:
            raise HTTPException(status_code=400, detail="Unsupported tool.")
        return {"status": "executed", "tool": name, "result": result}
    except FlagsmithAPIError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
