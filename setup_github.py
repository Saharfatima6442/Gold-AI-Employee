#!/usr/bin/env python
"""
Setup script: stages project, commits, creates GitHub repo, and pushes.
Writes detailed output to setup_github_log.txt
"""
import subprocess, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG  = os.path.join(ROOT, "setup_github_log.txt")

def run(cmd, cwd=None, shell=False):
    cwd = cwd or ROOT
    result = subprocess.run(
        cmd if shell else cmd.split(),
        capture_output=True, text=True, cwd=cwd, shell=shell
    )
    out = (result.stdout + result.stderr).strip()
    log(f"$ {cmd if isinstance(cmd, str) else ' '.join(cmd)}\n{out}\n(rc={result.returncode})\n")
    return result

def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

# Clear log
open(LOG, "w").close()
log("=== Gold AI Employee — GitHub Setup ===\n")

# 1. Configure git user if not set
run("git config user.name Saharfatima6442")
run("git config user.email Saharfatima6442@users.noreply.github.com")

# 2. Check git remote
r = run("git remote -v")
has_remote = "origin" in (r.stdout + r.stderr)

# 3. Stage all files (respecting .gitignore)
run("git add .")
run("git status")

# 4. Commit
run('git commit -m "Initial commit: Gold Tier AI Employee system\n\nIncludes:\n- Odoo 17 ERP (Docker)\n- LinkedIn & Facebook browser automation\n- Social media scheduler\n- Weekly CEO briefings\n- Audit logging & error recovery\n- Odoo MCP server\n- Ralph Wiggum stop hook for Claude Code\n\nCo-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>"')

# 5. Create GitHub repo if no remote
if not has_remote:
    r2 = run(
        "gh repo create Gold-AI-Employee --public --description "
        "\"Gold Tier AI Employee: Odoo ERP + Social Media Automation + CEO Briefings + Claude Code MCP tools\" "
        "--source . --remote origin --push",
        shell=True
    )
    if r2.returncode != 0:
        log("gh repo create failed, trying manual remote add + push...")
        run("git remote add origin https://github.com/Saharfatima6442/Gold-AI-Employee.git")
        run("git branch -M main")
        run("git push -u origin main")
else:
    run("git branch -M main")
    run("git push -u origin main")

log("\n=== Done ===")
print("Setup complete. Check setup_github_log.txt for details.")
