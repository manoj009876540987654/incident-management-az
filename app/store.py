from __future__ import annotations

from typing import Dict, Any, Optional


class IncidentStore:
    def __init__(self):
        self._db: Dict[str, Dict[str, Any]] = {}

    def create(self, incident_id: str, alert: Dict[str, Any], decision: Dict[str, Any], ticket: Dict[str, str]):
        self._db[incident_id] = {
            "incidentId": incident_id,
            "alert": alert,
            "decision": decision,
            "ticket": ticket,
            "state": "WaitingApproval",
            "execution": None,
        }

    def get(self, incident_id: str) -> Optional[Dict[str, Any]]:
        return self._db.get(incident_id)

    def update(self, incident_id: str, **patch):
        if incident_id in self._db:
            self._db[incident_id].update(patch)