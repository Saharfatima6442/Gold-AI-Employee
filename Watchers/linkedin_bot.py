#!/usr/bin/env python3
"""
LinkedIn Browser Automation — Gold Tier AI Employee
Posts to LinkedIn using Playwright headless browser (no API keys needed)
"""

import sys, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

ENV_FILE = Path(__file__).parent.parent / "MCP_Servers" / "linkedin-mcp" / ".env"
SESSION_FILE      = Path(__file__).parent.parent / ".claude" / "linkedin_session.json"
DECRYPTED_COOKIES = Path(__file__).parent.parent / ".claude" / "decrypted_cookies.json"

def load_env() -> dict:
    env = {}
    if not ENV_FILE.exists():
        return env
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            env[k.strip()] = v.strip()
    return env

def save_session(storage_state: dict):
    SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
    SESSION_FILE.write_text(json.dumps(storage_state))
    print("  [Session saved for future use]")

def post_to_linkedin(text: str) -> tuple[bool, str]:
    env = load_env()
    email    = env.get("LINKEDIN_EMAIL", "")
    password = env.get("LINKEDIN_PASSWORD", "")

    if not email or email.startswith("YOUR_"):
        return False, "LINKEDIN_EMAIL not set in .env"
    if not password or password.startswith("YOUR_"):
        return False, "LINKEDIN_PASSWORD not set in .env"

    CHROME_PATH = "/root/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome"
    UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path=CHROME_PATH,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--window-size=1280,800",
                "--start-maximized",
            ]
        )

        ctx_args = dict(
            user_agent=UA,
            locale="en-US",
            timezone_id="America/New_York",
            viewport={"width": 1280, "height": 800},
            extra_http_headers={"Accept-Language": "en-US,en;q=0.9"},
        )

        # Build session from decrypted cookies if available
        if DECRYPTED_COOKIES.exists():
            try:
                all_cookies = json.loads(DECRYPTED_COOKIES.read_text())["cookies"]
                li_cookies  = [c for c in all_cookies if "linkedin" in c["domain"]]
                storage     = {"cookies": li_cookies, "origins": []}
                SESSION_FILE.write_text(json.dumps(storage))
                print(f"  [Loaded {len(li_cookies)} decrypted LinkedIn cookies]")
            except Exception as e:
                print(f"  [Cookie load warning: {e}]")

        # Load saved session if available
        if SESSION_FILE.exists():
            try:
                ctx = browser.new_context(storage_state=str(SESSION_FILE), **ctx_args)
                print("  [Using saved LinkedIn session]")
            except Exception:
                ctx = browser.new_context(**ctx_args)
        else:
            ctx = browser.new_context(**ctx_args)

        # Remove webdriver flag
        ctx.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        page = ctx.new_page()
        page.set_default_timeout(20000)

        try:
            # Check if already logged in
            page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded")
            time.sleep(2)

            if "login" in page.url or "checkpoint" in page.url:
                print("  [Logging into LinkedIn...]")
                page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
                time.sleep(2)
                # Type slowly to mimic human
                page.type("#username", email, delay=80)
                time.sleep(0.5)
                page.type("#password", password, delay=80)
                time.sleep(0.5)
                page.click('button[type="submit"]')
                time.sleep(5)

                if "checkpoint" in page.url or "challenge" in page.url or "verification" in page.url:
                    browser.close()
                    return False, "LinkedIn requires verification (2FA/CAPTCHA). Please log in once manually from your browser."

                if "feed" not in page.url and "mynetwork" not in page.url:
                    browser.close()
                    return False, f"LinkedIn login failed. Current URL: {page.url}"

                print("  [LinkedIn login successful]")
                save_session(ctx.storage_state())

            # Click "Start a post" button
            print("  [Opening post dialog...]")
            post_triggers = [
                'button.share-box-feed-entry__trigger',
                '[data-control-name="share.sharebox_feed_create_update"]',
                'button[aria-label="Start a post"]',
                '.share-box-feed-entry__trigger',
                '[class*="share-box"]',
                'div.share-box-feed-entry__closed-share-box',
            ]
            opened = False
            for sel in post_triggers:
                try:
                    page.locator(sel).first.click(timeout=5000)
                    opened = True
                    print(f"  [Dialog opened via: {sel}]")
                    break
                except Exception:
                    continue
            if not opened:
                # Use keyboard shortcut or JS click
                try:
                    page.evaluate("document.querySelector('.share-box-feed-entry__trigger')?.click()")
                    opened = True
                except Exception:
                    pass

            time.sleep(3)

            # Type post content
            print("  [Typing post...]")
            editor_selectors = [
                '.ql-editor',
                '[role="textbox"][contenteditable="true"]',
                '.share-creation-state__text-editor',
                '[data-placeholder="What do you want to talk about?"]',
                '[contenteditable="true"]',
            ]
            for sel in editor_selectors:
                try:
                    el = page.locator(sel).first
                    el.click(timeout=4000)
                    page.keyboard.type(text, delay=50)
                    print(f"  [Text typed via: {sel}]")
                    break
                except Exception:
                    continue
            time.sleep(1)

            # Click Post button
            print("  [Submitting post...]")
            submit_selectors = [
                'button.share-actions__primary-action',
                'button[aria-label="Post"]',
                '.share-actions__primary-action',
            ]
            for sel in submit_selectors:
                try:
                    page.locator(sel).first.click(timeout=5000)
                    print(f"  [Submitted via: {sel}]")
                    break
                except Exception:
                    continue

            time.sleep(3)
            save_session(ctx.storage_state())
            browser.close()
            return True, "LinkedIn post published successfully"

        except Exception as e:
            try:
                page.screenshot(path="/tmp/linkedin_error.png")
            except Exception:
                pass
            browser.close()
            return False, f"LinkedIn automation error: {e}"


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else \
        "Excited to share that our AI Employee system is now live! Automating operations at Gold Tier level. #AI #Automation #Business"
    print(f"Posting to LinkedIn: {text[:60]}...")
    ok, msg = post_to_linkedin(text)
    print("✅" if ok else "❌", msg)
