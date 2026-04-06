#!/usr/bin/env python3
"""
Browser Login Helper — Gold Tier AI Employee
Opens a VISIBLE browser window via WSLg.
Logs into LinkedIn and Facebook, saves sessions for automation.
"""

import json, time
from pathlib import Path
from playwright.sync_api import sync_playwright

VAULT        = Path(__file__).parent.parent
SESSION_DIR  = VAULT / ".claude"
ENV_FILE     = VAULT / "MCP_Servers" / "linkedin-mcp" / ".env"
CHROME_PATH  = "/root/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome"

def load_env():
    env = {}
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            env[k.strip()] = v.strip()
    return env

def login_and_save(platform: str, url: str, session_file: Path):
    env      = load_env()
    email    = env.get(f"{platform.upper()}_EMAIL", "")
    password = env.get(f"{platform.upper()}_PASSWORD", "")

    print(f"\n{'='*50}")
    print(f"  Opening {platform} — visible browser window")
    print(f"  If verification appears, complete it manually")
    print(f"{'='*50}")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,          # VISIBLE window via WSLg
            executable_path=CHROME_PATH,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled",
                  "--window-size=1100,750", "--disable-infobars"]
        )
        ctx = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            viewport={"width": 1100, "height": 750},
        )
        ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
        page = ctx.new_page()

        if platform == "linkedin":
            page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
            time.sleep(2)
            page.type("#username", email, delay=80)
            page.type("#password", password, delay=80)
            page.click('button[type="submit"]')
            print(f"  Credentials submitted. Waiting for login...")
            time.sleep(5)

            # Wait up to 3 minutes — user can complete verification on screen
            print("  ⚠️  If a verification window appeared, check your email and enter the code in the browser.")
            for i in range(36):
                cur = page.url
                if "feed" in cur or "mynetwork" in cur or "jobs" in cur or "home" in cur:
                    print("  ✅ LinkedIn login successful!")
                    break
                if i % 4 == 0:
                    print(f"  Waiting {i*5}s... (URL: {cur[:70]})")
                time.sleep(5)

        elif platform == "facebook":
            page.goto("https://www.facebook.com/", wait_until="domcontentloaded")
            time.sleep(3)
            # Try multiple selectors for email field
            for sel in ['#email', '[name="email"]', '[type="email"]', '[data-testid="royal_email"]']:
                try:
                    page.fill(sel, email, timeout=5000)
                    print(f"  Email filled via: {sel}")
                    break
                except Exception:
                    continue
            for sel in ['#pass', '[name="pass"]', '[type="password"]', '[data-testid="royal_pass"]']:
                try:
                    page.fill(sel, password, timeout=5000)
                    print(f"  Password filled via: {sel}")
                    break
                except Exception:
                    continue
            # Click login
            for sel in ['[name="login"]', 'button[type="submit"]', '[data-testid="royal_login_button"]']:
                try:
                    page.click(sel, timeout=5000)
                    print(f"  Login clicked via: {sel}")
                    break
                except Exception:
                    continue
            print(f"  Credentials submitted. Waiting for login...")
            time.sleep(5)

            for _ in range(12):
                cur = page.url
                if "facebook.com" in cur and "login" not in cur and "checkpoint" not in cur and "two_step" not in cur:
                    print("  ✅ Facebook login successful!")
                    break
                print(f"  Waiting... (URL: {cur[:70]})")
                time.sleep(5)

        # Save session
        storage = ctx.storage_state()
        session_file.parent.mkdir(parents=True, exist_ok=True)
        session_file.write_text(json.dumps(storage))
        print(f"  Session saved: {len(storage.get('cookies', []))} cookies")
        browser.close()


if __name__ == "__main__":
    print("Gold Tier AI Employee — Browser Login")
    print("A browser window will open on your screen.\n")

    login_and_save(
        "linkedin",
        "https://www.linkedin.com/login",
        SESSION_DIR / "linkedin_session.json"
    )

    login_and_save(
        "facebook",
        "https://www.facebook.com/login",
        SESSION_DIR / "facebook_session.json"
    )

    print("\n✅ Both sessions saved. Running scheduler now...")
    import subprocess
    result = subprocess.run(
        ["python3", str(Path(__file__).parent / "social_media_scheduler.py")],
        capture_output=False
    )
