from __future__ import annotations

from typing import Dict, Any, Literal, Optional, List
from app.sop_retriever import retrieve_sop


AlertName = Literal["ApacheStopped", "MySQLStopped"]
Service = Literal["apache", "mysql"]


class DecisionEngine:
    def __init__(self, sop_dir: str):
        self.sop_dir = sop_dir

    def build_decision(
        self,
        *,
        alertName: AlertName,
        service: Service,
        vmHost: str,
        symptoms: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        symptoms = symptoms or ["service stopped"]

        ai_rca = (
            f"AI hypothesis: The {service} service appears to be stopped on {vmHost}. "
            "Likely causes include service failure, misconfiguration, missing dependencies, "
            "or upstream connectivity failures. Verification is required."
        )

        sop = retrieve_sop(sop_dir=self.sop_dir, alertName=alertName, service=service)

        if sop:
            return {
                "aiRca": ai_rca,
                "sopFound": True,
                "sopSolution": sop["sopSolution"],
                "sopCommandId": sop["sopCommandId"],
                "whyFromSop": sop["whyFromSop"],
                "aiRemediation": None,
            }

        # SOP not found: empty SOP section + AI remediation
        if service == "apache":
            cmd_suggestion = "apache_ai_diagnostics_then_restart_verify_1"
        else:
            cmd_suggestion = "mysql_ai_diagnostics_then_restart_verify_1"

        ai_rem_text = (
            f"AI remediation (diagnostics + safe restart) for {service} stopped on {vmHost}:\n"
            "1) Check systemd status:\n"
            f"   sudo systemctl status {service}.service --no-pager\n"
            "2) Check recent logs:\n"
            f"   sudo journalctl -u {service}.service -n 100 --no-pager\n"
            "3) If failed/crashed, restart:\n"
            f"   sudo systemctl restart {service}.service\n"
            "4) Verify it is active:\n"
            f"   sudo systemctl is-active {service}.service\n"
            "\nIf verification fails after restart, stop further changes and escalate."
        )

        return {
            "aiRca": ai_rca,
            "sopFound": False,
            "sopSolution": "SOP not found",
            "sopCommandId": "N/A",
            "whyFromSop": "SOP not found",
            "aiRemediation": {
                "enabled": True,
                "remediationText": ai_rem_text,
                "whyAI": (
                    "SOP is not present for this alert/service, so AI provides safe diagnostic steps "
                    "using systemd status + journal logs and a verification-driven restart workflow."
                ),
                "commandIdSuggestion": cmd_suggestion,
            },
        }