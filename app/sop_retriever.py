from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict, Any


@dataclass
class SopResult:
    found: bool
    sopSolution: str = ""
    sopCommandId: str = ""
    whyFromSop: str = ""


def _extract_field(text: str, key: str) -> Optional[str]:
    m = re.search(rf"^{re.escape(key)}\s*:\s*(.+)$", text, flags=re.MULTILINE)
    return m.group(1).strip() if m else None


def _extract_solution_block(text: str) -> Optional[str]:
    # SOP Solution: ... until SOP Command:
    m = re.search(r"SOP Solution:\s*(.+?)\s*\nSOP Command:\s*",
                  text, flags=re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else None


def _extract_command_id(text: str) -> Optional[str]:
    m = re.search(r"commandId\s*:\s*(.+)$", text, flags=re.MULTILINE | re.IGNORECASE)
    return m.group(1).strip() if m else None


def _extract_why(text: str) -> Optional[str]:
    m = re.search(r"^Why:\s*(.+)$", text, flags=re.MULTILINE | re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else None


def retrieve_sop(*, sop_dir: str, alertName: str, service: str) -> Optional[Dict[str, Any]]:
    base = Path(sop_dir) / service
    if not base.exists():
        return None

    for md in base.glob("*.md"):
        content = md.read_text(encoding="utf-8")

        if _extract_field(content, "alertName") != alertName:
            continue
        if _extract_field(content, "service") != service:
            continue

        sol = _extract_solution_block(content)
        cmd_id = _extract_command_id(content)
        why = _extract_why(content)

        if sol and cmd_id and why:
            return {"sopSolution": sol, "sopCommandId": cmd_id, "whyFromSop": why}

    return None