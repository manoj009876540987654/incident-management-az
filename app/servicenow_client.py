from __future__ import annotations

import requests
from base64 import b64encode
from typing import Dict, Any


def create_service_now_incident(
    *,
    instance_url: str,
    user: str,
    password: str,
    table: str,
    urgency: str,
    impact: str,
    alert: Dict[str, Any],
    decision: Dict[str, Any],
) -> Dict[str, str]:
    url = f"{instance_url}/api/now/table/{table}"
    auth = b64encode(f"{user}:{password}".encode("utf-8")).decode("utf-8")

    alert_name = alert.get("alertName", "Alert")
    vm_host = alert.get("vmHost", "vm")
    service = alert.get("service", "service")

    short_description = f"[Agent] {alert_name} on {service} ({vm_host})"

    sop_solution = decision.get("sopSolution", "")
    sop_cmd_id = decision.get("sopCommandId", "")
    why = decision.get("whyFromSop", "")

    description_parts = [
        f"AI RCA (hypothesis):\n{decision.get('aiRca','')}",
        f"SOP Solution / Status:\n{sop_solution}",
        f"SOP Command ID:\n{sop_cmd_id}",
        f"Why (from SOP):\n{why}",
    ]

    ai_rem = decision.get("aiRemediation")
    if ai_rem and ai_rem.get("enabled"):
        description_parts.append(f"AI Remediation:\n{ai_rem.get('remediationText','')}"
        description_parts.append(f"AI Why:\n{ai_rem.get('whyAI','')}"
        description_parts.append(f"AI commandIdSuggestion:\n{ai_rem.get('commandIdSuggestion','')}"

    payload = {
        "short_description": short_description,
        "description": "\n\n".join(description_parts),
        "urgency": urgency,
        "impact": impact,
    }

    headers = {
        "Authorization": f"Basic {auth}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    r = requests.post(url, headers=headers, json=payload, timeout=60)
    r.raise_for_status()
    data = r.json()

    result = data.get("result", {})
    sys_id = result.get("sys_id")
    ticket_no = result.get("number") or sys_id
    ticket_link = f"{instance_url}/nav_to.do?uri=incident.do?sys_id={sys_id}"

    return {"ticketNumber": str(ticket_no), "ticketLink": ticket_link}