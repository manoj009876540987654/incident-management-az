from __future__ import annotations

from typing import Dict, Any, Optional

import paramiko

from app.command_allowlist import ALLOWLIST, validate_command


def execute_command_via_ssh(
    *,
    command_id: str,
    host: str,
    user: str,
    key_path: Optional[str] = None,
    password: Optional[str] = None,
    sudo: bool = True,
) -> Dict[str, Any]:
    if command_id not in ALLOWLIST:
        return {
            "success": False,
            "commandId": command_id,
            "error": "commandId not allow-listed",
        }

    cmd = ALLOWLIST[command_id]
    validate_command(cmd)

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    connect_kwargs: Dict[str, Any] = dict(
        hostname=host,
        username=user,
        timeout=30,
        banner_timeout=30,
        auth_timeout=30,
        look_for_keys=False,
        allow_agent=False,
    )

    # Provide auth method explicitly
    if key_path:
        connect_kwargs["key_filename"] = key_path
    else:
        connect_kwargs["password"] = password

    ssh.connect(**connect_kwargs)

    # Execute with PTY so sudo prompts are handled (if sudoers is configured)
    stdin, stdout, stderr = ssh.exec_command(cmd, get_pty=True)

    out = stdout.read().decode("utf-8", errors="ignore")
    err = stderr.read().decode("utf-8", errors="ignore")
    exit_code = stdout.channel.recv_exit_status()

    ssh.close()

    return {
        "success": exit_code == 0,
        "commandId": command_id,
        "executedCommand": cmd,
        "exitCode": exit_code,
        "stdout": out[-4000:],
        "stderr": err[-4000:],
    }