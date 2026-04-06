#!/usr/bin/env python3
"""
Chrome Cookie Extractor — Gold Tier AI Employee
Extracts LinkedIn and Facebook cookies from Windows Chrome
and saves them as Playwright session files.
NOTE: Close Chrome before running this script.
"""

import sqlite3, json, shutil, os, tempfile
from pathlib import Path

VAULT        = Path(__file__).parent.parent
SESSION_DIR  = VAULT / ".claude"
CHROME_COOKIES_LIVE = Path("/mnt/c/Users/Saeed/AppData/Local/Google/Chrome/User Data/Default/Network/Cookies")
CHROME_COOKIES_COPY = VAULT / ".claude" / "chrome_cookies.db"
# Use copied file if available (copy_cookies.bat creates this), else try live file
CHROME_COOKIES = CHROME_COOKIES_COPY if CHROME_COOKIES_COPY.exists() else CHROME_COOKIES_LIVE

TARGETS = {
    "linkedin": {
        "domains": [".linkedin.com", "linkedin.com", "www.linkedin.com"],
        "session_file": SESSION_DIR / "linkedin_session.json",
    },
    "facebook": {
        "domains": [".facebook.com", "facebook.com", "www.facebook.com"],
        "session_file": SESSION_DIR / "facebook_session.json",
    },
}

def extract_cookies(domains: list) -> list:
    """Copy and query Chrome cookie DB (Chrome must be closed)."""
    # Copy to temp to avoid lock issues
    tmp = tempfile.mktemp(suffix=".db")
    shutil.copy2(str(CHROME_COOKIES), tmp)

    conn = sqlite3.connect(tmp)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    placeholders = ",".join("?" * len(domains))
    cur.execute(
        f"SELECT host_key, name, value, path, expires_utc, is_secure, is_httponly, samesite "
        f"FROM cookies WHERE host_key IN ({placeholders})",
        domains
    )
    rows = cur.fetchall()
    conn.close()
    os.unlink(tmp)

    cookies = []
    for row in rows:
        cookies.append({
            "name":     row["name"],
            "value":    row["value"],
            "domain":   row["host_key"],
            "path":     row["path"],
            "expires":  row["expires_utc"] / 1000000 - 11644473600 if row["expires_utc"] > 0 else -1,
            "httpOnly": bool(row["is_httponly"]),
            "secure":   bool(row["is_secure"]),
            "sameSite": ["Strict", "Lax", "None"][row["samesite"]] if row["samesite"] in (0,1,2) else "Lax",
        })
    return cookies


def main():
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    print("=== Chrome Cookie Extractor ===\n")

    if not CHROME_COOKIES.exists():
        print("❌ Chrome cookie file not found. Make sure Chrome is installed.")
        return

    for platform, cfg in TARGETS.items():
        print(f"Extracting {platform} cookies...")
        try:
            cookies = extract_cookies(cfg["domains"])
            if not cookies:
                print(f"  ⚠️  No cookies found for {platform}. Are you logged in to {platform} in Chrome?")
                continue

            session = {"cookies": cookies, "origins": []}
            cfg["session_file"].write_text(json.dumps(session, indent=2))
            print(f"  ✅ {len(cookies)} cookies saved → {cfg['session_file'].name}")
        except Exception as e:
            print(f"  ❌ Error: {e}")
            print(f"     → Make sure Chrome is CLOSED before running this script")

    print("\nDone. Run the bots now.")


if __name__ == "__main__":
    main()
