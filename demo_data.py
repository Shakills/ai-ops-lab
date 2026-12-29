"""Generate synthetic example reports and runbooks locally."""
from pathlib import Path

FILES = {
    'examples/knowledge/application.md': '# Application and data import runbook (synthetic)\nFor a CSV or Excel import error, confirm the supported format, headers and required fields.\nValidate encoding, duplicate identifiers and missing values against the documented schema.\nReview error messages and test with synthetic records before retrying.\nDo not write to production databases without authorization and validated recovery procedures.\n',
    'examples/knowledge/endpoint.md': '# Windows endpoint runbook (synthetic)\nFor a slow Windows workstation, confirm symptom timing, available storage and current update status.\nReview relevant event logs and device health with authorized tools.\nCollect error messages and confirm whether the issue is reproducible.\nSchedule disruptive maintenance with user approval; escalate recurring crashes.\n',
    'examples/knowledge/identity.md': '# Identity and login runbook (synthetic)\nFor a password reset, verify identity using the approved service desk procedure.\nDo not collect passwords, recovery codes or MFA secrets in tickets.\nCheck for account lockout, confirmed service health and recent changes, using authorized tools.\nNever bypass MFA. Escalate suspicious login activity to security.\nDocument the result without credentials.\n',
    'examples/knowledge/network.md': '# Network connectivity runbook (synthetic)\nFor Windows networking issues, establish whether one workstation or multiple users are affected.\nAn IPv4 address starting with 169.254 can indicate automatic private IP addressing (APIPA) when DHCP is unavailable.\nCheck link status, network adapter state, assigned IP address, gateway and DNS settings.\nCompare a known-working device on the same network.\nRecord observations and escalate suspected DHCP or switch issues to the network team.\nDo not change shared infrastructure or firewall settings without approval.\n',
    'examples/knowledge/security.md': '# Security incident runbook (synthetic)\nTreat suspected phishing, malware, ransomware or credential theft as urgent.\nFollow approved security reporting channels and preserve relevant evidence.\nDo not open suspicious attachments or request passwords.\nEscalate urgently to security responders; avoid unapproved remediation.\n',
    'examples/reports/import-run.txt': 'SYNTHETIC DEMO — overnight import\n08:00 Import started for example file.\n08:01 Warning: five rows have missing department codes.\n08:02 Error: duplicate synthetic reference detected.\n08:03 Import paused for reviewer.\n08:12 Duplicate removed from test input; validation passed.\n08:13 Resolved: import completed in the demo environment.\n',
    'examples/reports/network-check.txt': 'SYNTHETIC DEMO — workstation connectivity\n09:10 User reports no internet access.\n09:12 DHCP lease renewal failed; APIPA address observed.\n09:15 Warning: test switch port showed intermittent link.\n09:18 Network team contacted; remediation pending.\n',
}

def create(root="."):
    root = Path(root)
    for name, content in FILES.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(content, encoding="utf-8")

if __name__ == "__main__":
    create()
    print("Synthetic data ready under examples/")
