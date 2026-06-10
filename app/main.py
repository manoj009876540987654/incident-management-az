from __future__ import annotations

import os
import uuid
from typing import Optional, Dict, Any, List, Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from dotenv import load_dotenv

from app.store import IncidentStore
from app.decision_engine import DecisionEngine, AlertName, Service
from app.servicenow_client import create_service_now_incident
from app.teams_adaptive_card import build_adaptive_card
from app.ssh_exec import execute_command_via_ssh


load_dotenv()

app = FastAPI(title="Incident Agent Demo (Demo-ready, interactive card)")

store = IncidentStore()
engine = DecisionEngine(sop_dir=os.environ.get("SOP_DIR", "sop"))

ACTION_TOKEN = os.environ["ACTION_TOKEN"]

# ServiceNow
SN_URL = os.environ["SERVICENOW_INSTANCE_URL"]
SN_USER = os.environ["SERVICENOW_USER"]
SN_PASS = os.environ["SERVICENOW_PASS"]
SN_TABLE = os.environ.get("SERVICENOW_TABLE", "incident")
SN_URGENCY = os.environ.get("SERVICENOW_URGENCY", "2")
SN_IMPACT = os.environ.get("SERVICENOW_IMPACT", "2")

# SSH
SSH_HOST = os.environ["SSH_HOST"]
SSH_USER = os.environ["SSH_USER"]
SSH_KEY_PATH = os.environ.get("SSH_KEY_PATH")
SSH_PASSWORD = os.environ.get("SSH_PASSWORD")
SSH_SUDO = os.environ.get("SSH_SUDO", "true").lower() == "true"


class AlertIn(BaseModel):
    alertName: AlertName
    vmHost: str
    service: Service
    timestamp: Optional[str] = None
    symptoms: Optional[List[str]] = None


class ApproveRejectIn(BaseModel):
    actionToken: str
    user: Optional[str] = None
    note: Optional[str] = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/alerts")
def create_alert(alert: AlertIn) -> Dict[str, Any]:
    incident_id = str(uuid.uuid4())

    decision = engine.build_decision(
        alertName=alert.alertName,
        service=alert.service,
        vmHost=alert.vmHost,
        symptoms=alert.symptoms,
    )

    ticket = create_service_now_incident(
        instance_url=SN_URL,
        user=SN_USER,
        password=SN_PASS,
        table=SN_TABLE,
        urgency=SN_URGENCY,
        impact=SN_IMPACT,
        alert=alert.model_dump(),
        decision=decision,
    )

    store.create(incident_id, alert.model_dump(), decision, ticket)

    card = build_adaptive_card(
        incident_id=incident_id,
        alert=alert.model_dump(),
        decision=decision,
        ticket=ticket,
        action_token=ACTION_TOKEN,
        state="WaitingApproval",
    )

    return {"incidentId": incident_id, "adaptiveCard": card}


def _require_token(body: ApproveRejectIn):
    if body.actionToken != ACTION_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid actionToken")


@app.post("/incident/{incident_id}/approve")
def approve_incident(incident_id: str, body: ApproveRejectIn) -> Dict[str, Any]:
    _require_token(body)

    inc = store.get(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="incidentId not found")
    if inc["state"] != "WaitingApproval":
        return {"status": "ignored", "incidentId": incident_id, "state": inc["state"]}

    decision = inc["decision"]

    if decision.get("sopFound"):
        command_id = decision["sopCommandId"]
    else:
        command_id = decision["aiRemediation"]["commandIdSuggestion"]

    result = execute_command_via_ssh(
        command_id=command_id,
        host=SSH_HOST,
        user=SSH_USER,
        key_path=SSH_KEY_PATH,
        password=SSH_PASSWORD,
        sudo=SSH_SUDO,
    )

    store.update(
        incident_id,
        state="Approved",
        execution=result,
        approvedBy=body.user,
        approvalNote=body.note,
    )

    return {"status": "success" if result.get("success") else "failure", "incidentId": incident_id, "execution": result}


@app.post("/incident/{incident_id}/reject")
def reject_incident(incident_id: str, body: ApproveRejectIn) -> Dict[str, Any]:
    _require_token(body)

    inc = store.get(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="incidentId not found")
    if inc["state"] != "WaitingApproval":
        return {"status": "ignored", "incidentId": incident_id, "state": inc["state"]}

    store.update(
        incident_id,
        state="Rejected",
        rejectedBy=body.user,
        rejectionNote=body.note,
    )

    return {"status": "rejected", "incidentId": incident_id}