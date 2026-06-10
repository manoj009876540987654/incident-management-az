from __future__ import annotations
from typing import Dict, Any


def build_adaptive_card(
    *,
    incident_id: str,
    alert: Dict[str, Any],
    decision: Dict[str, Any],
    ticket: Dict[str, str],
    action_token: str,
    state: str = "WaitingApproval",
) -> Dict[str, Any]:
    approve_data = {"incidentId": incident_id, "decision": "approve", "actionToken": action_token}
    reject_data = {"incidentId": incident_id, "decision": "reject", "actionToken": action_token}

    ai_rca = decision.get("aiRca", "")
    sop_solution = decision.get("sopSolution", "")
    sop_cmd_id = decision.get("sopCommandId", "")
    why = decision.get("whyFromSop", "")

    ai_remediation = decision.get("aiRemediation")
    if ai_remediation and ai_remediation.get("enabled"):
        ai_rem_text = ai_remediation.get("remediationText", "")
    else:
        ai_rem_text = "AI remediation not used (SOP found)."

    return {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.4",
        "body": [
            {"type": "TextBlock", "size": "Medium", "weight": "Bolder", "text": "Incident Alert"},
            {"type": "TextBlock", "wrap": True, "text": f"Alert: {alert.get('alertName','')}" },
            {"type": "TextBlock", "wrap": True, "text": f"VM: {alert.get('vmHost','')}" },
            {"type": "TextBlock", "wrap": True, "text": f"Service: {alert.get('service','')}" },

            {"type": "TextBlock", "separator": True, "spacing": "Medium", "text": " "},
            {"type": "TextBlock", "weight": "Bolder", "text": "AI RCA (Hypothesis)"},
            {"type": "TextBlock", "wrap": True, "text": ai_rca},

            {"type": "TextBlock", "separator": True, "spacing": "Medium", "text": " "},
            {"type": "TextBlock", "weight": "Bolder", "text": "SOP Solution"},
            {"type": "TextBlock", "wrap": True, "text": sop_solution},

            {"type": "TextBlock", "weight": "Bolder", "text": "SOP Command ID"},
            {"type": "TextBlock", "wrap": True, "text": sop_cmd_id},

            {"type": "TextBlock", "weight": "Bolder", "text": "Why (from SOP)"},
            {"type": "TextBlock", "wrap": True, "text": why},

            {"type": "TextBlock", "separator": True, "spacing": "Medium", "text": " "},
            {"type": "TextBlock", "weight": "Bolder", "text": "AI Remediation"},
            {"type": "TextBlock", "wrap": True, "text": ai_rem_text},

            {"type": "TextBlock", "separator": True, "spacing": "Medium", "text": " "},
            {"type": "TextBlock", "weight": "Bolder", "text": "ServiceNow Ticket"},
            {"type": "TextBlock", "wrap": True, "text": f"{ticket.get('ticketNumber','')}\n{ticket.get('ticketLink','')}" },
        ],
        "actions": [
            {"type": "Action.Submit", "title": "Approve", "data": approve_data},
            {"type": "Action.Submit", "title": "Reject", "data": reject_data},
        ],
    }