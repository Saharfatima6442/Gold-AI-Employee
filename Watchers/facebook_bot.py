#!/usr/bin/env python3
"""
Facebook Browser Automation — Gold Tier AI Employee
Posts to a Facebook Page using Playwright visible browser via WSLg display.

Proven working flow (March 2026):
  1. Load saved session → verify login state
  2. Fallback to fresh login if session expired
  3. Navigate to Page → dismiss any "See more" modal
  4. Open "What's on your mind?" composer (wait for contenteditable)
  5. Type message → Escape x1 to dismiss hashtag autocomplete
  6. Click "Next" inside the dialog (step 1 of 2)
  7. Click "Post" inside the dialog (step 2 of 2)
  8. Dismiss "Speak With People Directly" upsell with "Not now"
  9. Save session
"""

import os, sys, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

ENV_FILE     = Path(__file__).parent.parent / "MCP_Servers" / "linkedin-mcp" / ".env"
SESSION_FILE = Path(__file__).parent.parent / ".claude" / "facebook_session.json"
CHROME_PATH  = "/root/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome"
UA           = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

# Required for visible browser via WSLg
os.environ.setdefault("DISPLAY", ":0")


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


def _is_logged_in(page) -> bool:
    """True if the current page shows a logged-in Facebook header."""
    try:
        # Logged-out pages show email/pass header inputs
        if page.locator('input[name="email"]').count() > 0:
            return False
        if "login" in page.url.lower() or "recover" in page.url.lower():
            return False
        return True
    except Exception:
        return False


def _dismiss_modals(page):
    """Close any blocking popup/modal (e.g. 'See more from Page' gate)."""
    for sel in [
        '[aria-label="Close"]',
        'div[role="dialog"] [aria-label="Close"]',
        '[aria-label="Dismiss"]',
    ]:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=1500):
                el.click()
                time.sleep(1)
                return True
        except Exception:
            pass
    return False


def post_to_facebook(message: str, page_id: str = None) -> tuple[bool, str]:
    env      = load_env()
    email    = env.get("FACEBOOK_EMAIL", "")
    password = env.get("FACEBOOK_PASSWORD", "")
    page_id  = page_id or env.get("FACEBOOK_PAGE_ID", "")

    if not email or email.startswith("YOUR_"):
        return False, "FACEBOOK_EMAIL not set in .env"
    if not password or password.startswith("YOUR_"):
        return False, "FACEBOOK_PASSWORD not set in .env"
    if not page_id:
        return False, "FACEBOOK_PAGE_ID not set in .env"

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,          # Must be visible — headless gets blocked by FB
            executable_path=CHROME_PATH,
            args=[
                "--no-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--window-size=1280,800",
                "--disable-infobars",
            ]
        )

        ctx_kwargs = dict(
            user_agent=UA,
            viewport={"width": 1280, "height": 800},
            locale="en-US",
        )

        # ── Load saved session ────────────────────────────────────────────────
        if SESSION_FILE.exists():
            ctx_kwargs["storage_state"] = str(SESSION_FILE)

        ctx = browser.new_context(**ctx_kwargs)
        ctx.add_init_script(
            "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
        )
        pg = ctx.new_page()

        try:
            # ── Verify session ────────────────────────────────────────────────
            print("  [Checking Facebook session...]")
            pg.goto("https://www.facebook.com/", wait_until="domcontentloaded")
            time.sleep(4)

            if not _is_logged_in(pg):
                # Session expired — fresh login
                print("  [Session expired, logging in fresh...]")
                ctx.close()
                ctx_kwargs.pop("storage_state", None)
                ctx = browser.new_context(**ctx_kwargs)
                ctx.add_init_script(
                    "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
                )
                pg = ctx.new_page()
                pg.goto("https://www.facebook.com/", wait_until="domcontentloaded")
                time.sleep(3)

                pg.locator('input[name="email"]').fill(email)
                pg.locator('input[name="pass"]').fill(password)
                for btn in ['button[name="login"]', 'button[type="submit"]']:
                    try:
                        pg.click(btn, timeout=3000)
                        break
                    except Exception:
                        pass
                time.sleep(6)

                if "login" in pg.url or "checkpoint" in pg.url:
                    browser.close()
                    return False, "Facebook login failed or requires 2FA — log in manually once."

                print("  [Fresh login successful]")

            # ── Navigate to the Page ──────────────────────────────────────────
            print(f"  [Navigating to page {page_id}...]")
            pg.goto(
                f"https://www.facebook.com/profile.php?id={page_id}",
                wait_until="domcontentloaded"
            )
            time.sleep(5)
            _dismiss_modals(pg)

            # "Switch Now" in case we land as personal profile
            for sel in [
                'div[role="button"]:has-text("Switch Now")',
                'a:has-text("Switch Now")',
            ]:
                try:
                    el = pg.locator(sel).first
                    if el.is_visible(timeout=3000):
                        el.click()
                        print("  [Switched to Page context]")
                        time.sleep(4)
                        break
                except Exception:
                    pass

            _dismiss_modals(pg)
            pg.evaluate("window.scrollTo(0,0)")
            time.sleep(1)

            # ── Open composer ─────────────────────────────────────────────────
            print("  [Opening post composer...]")
            opened = False
            for sel in [
                'div[aria-label="Write something to your Page\'s audience…"]',
                'div[role="button"]:has-text("What\'s on your mind")',
                'span:has-text("What\'s on your mind")',
                'div[role="button"]:has-text("Write something")',
            ]:
                try:
                    el = pg.locator(sel).first
                    if el.is_visible(timeout=3000):
                        el.scroll_into_view_if_needed()
                        el.click()
                        opened = True
                        time.sleep(5)
                        break
                except Exception:
                    pass

            # ── Wait for editor and type ──────────────────────────────────────
            print("  [Typing message...]")
            try:
                pg.wait_for_selector('[contenteditable="true"]', timeout=8000)
            except Exception:
                pass

            typed = False
            for sel in [
                '[contenteditable="true"][role="textbox"]',
                '[data-lexical-editor="true"]',
                '[contenteditable="true"]',
            ]:
                try:
                    el = pg.locator(sel).first
                    if el.is_visible(timeout=2000):
                        el.click()
                        time.sleep(0.5)
                        pg.keyboard.type(message, delay=15)
                        typed = True
                        break
                except Exception:
                    pass

            if not typed:
                browser.close()
                return False, "Could not find Facebook post text editor"

            time.sleep(2)

            # ── Dismiss hashtag autocomplete (Escape x1 only!) ────────────────
            pg.keyboard.press("Escape")
            time.sleep(2)

            if not pg.evaluate("() => !!document.querySelector('[role=\"dialog\"]')"):
                browser.close()
                return False, "Composer dialog closed unexpectedly after Escape"

            # ── Click "Next" INSIDE the dialog (step 1 of 2) ─────────────────
            print("  [Clicking Next in dialog...]")
            next_result = pg.evaluate("""() => {
                const dialog = document.querySelector('[role="dialog"]');
                if (!dialog) return {found: false, reason: 'no dialog'};
                const btns = [...dialog.querySelectorAll('[role="button"], button')];
                const btn = btns.find(b => {
                    const txt = (b.textContent || '').trim();
                    return txt === 'Next' && b.getAttribute('aria-disabled') !== 'true';
                });
                if (btn) {
                    const rect = btn.getBoundingClientRect();
                    if (rect.width > 30 && rect.top > 0) {
                        btn.click();
                        return {found: true, top: rect.top};
                    }
                }
                return {found: false};
            }""")

            if not next_result.get("found"):
                # No "Next" → try direct "Post" (some page types skip step 2)
                direct = pg.evaluate("""() => {
                    const dialog = document.querySelector('[role="dialog"]') || document;
                    const btns = [...dialog.querySelectorAll('[role="button"], button')];
                    const btn = btns.find(b => b.textContent?.trim() === 'Post'
                                          && b.getAttribute('aria-disabled') !== 'true');
                    if (btn) { btn.click(); return true; }
                    return false;
                }""")
                if not direct:
                    browser.close()
                    return False, "Neither Next nor Post button found in composer dialog"
                time.sleep(5)
            else:
                time.sleep(5)

                # ── Click "Post" in step 2 ────────────────────────────────────
                print("  [Clicking Post in step 2...]")
                post_result = pg.evaluate("""() => {
                    const dialog = document.querySelector('[role="dialog"]') || document;
                    const btns = [...dialog.querySelectorAll('[role="button"], button')];
                    let best = null;
                    for (let btn of btns) {
                        const txt = (btn.textContent || '').trim();
                        if (txt === 'Post' && btn.getAttribute('aria-disabled') !== 'true') {
                            const rect = btn.getBoundingClientRect();
                            if (rect.width > 30 && rect.top > 0) {
                                if (!best || rect.top > best._top) {
                                    best = btn; best._top = rect.top;
                                }
                            }
                        }
                    }
                    if (best) { best.click(); return {found: true}; }
                    return {found: false};
                }""")

                if not post_result.get("found"):
                    browser.close()
                    return False, "Post button not found in step 2 dialog"

            time.sleep(4)

            # ── Dismiss post-submit upsells ("Speak With People Directly") ────
            for _ in range(4):
                for text in ["Not now", "Not Now", "Skip", "Maybe later"]:
                    try:
                        el = pg.get_by_text(text, exact=True).first
                        if el.is_visible(timeout=1500):
                            el.click()
                            print(f"  [Dismissed upsell: '{text}']")
                            time.sleep(3)
                            break
                    except Exception:
                        pass
                else:
                    break

            time.sleep(2)

            # ── Save session & return ─────────────────────────────────────────
            SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
            SESSION_FILE.write_text(json.dumps(ctx.storage_state()))
            browser.close()
            return True, f"Facebook post published to page {page_id}"

        except Exception as e:
            try:
                pg.screenshot(path="/tmp/facebook_bot_error.png")
            except Exception:
                pass
            browser.close()
            return False, f"Facebook automation error: {e}"


if __name__ == "__main__":
    message = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else (
        "🚀 Big Milestone: Gold Tier AI Employee System is LIVE!\n\n"
        "After weeks of building, our Gold Tier AI Employee system is now fully operational!\n\n"
        "✅ Invoicing & Accounting — Odoo 17 ERP on Docker\n"
        "✅ Social Media Automation — Auto posts on schedule\n"
        "✅ Weekly CEO Briefings — Every Sunday at 8PM\n"
        "✅ Audit Logging — Every action tracked\n"
        "✅ Error Recovery — Self-healing system\n"
        "✅ MCP Servers — AI-powered tools with Claude\n\n"
        "The future of business is AI-first! 🤖\n\n"
        "#AIEmployee #Automation #GoldTier #Innovation"
    )
    env = load_env()
    pid = env.get("FACEBOOK_PAGE_ID", "61580726393195")
    print(f"Posting to Facebook page {pid}...")
    ok, msg = post_to_facebook(message, page_id=pid)
    print("✅" if ok else "❌", msg)
