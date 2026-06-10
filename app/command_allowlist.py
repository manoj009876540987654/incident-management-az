from __future__ import annotations

# commandId -> exact command template executed on VM
ALLOWLIST = {
    "apache_configtest_then_restart_1": "sudo apache2ctl configtest && sudo systemctl restart apache2",
    "mysql_restart_then_verify_1": "sudo systemctl restart mysql && sudo systemctl is-active mysql",

    # AI remediation suggestions must map to allow-listed commandIds
    "apache_ai_diagnostics_then_restart_verify_1": "sudo apache2ctl configtest && sudo systemctl restart apache2",
    "mysql_ai_diagnostics_then_restart_verify_1": "sudo systemctl restart mysql && sudo systemctl is-active mysql",
}

DENY_KEYWORDS = [
    "rm -rf", "rm -r", "unlink", "truncate", "mkfs", "dd ",
    "shutdown", "reboot", "poweroff", "halt",
    "killall", "pkill", "kill ",
    "useradd", "usermod", "groupadd",
    ":(){:|:&};:",
    "wget ", "curl ",
]


def validate_command(cmd: str) -> None:
    c = cmd.lower()
    for bad in DENY_KEYWORDS:
        if bad.lower() in c:
            raise ValueError(f"Blocked keyword detected: {bad}")