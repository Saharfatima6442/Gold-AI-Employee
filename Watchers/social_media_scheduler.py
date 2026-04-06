#!/usr/bin/env python3
"""
Social Media Scheduler — Gold Tier AI Employee
Reads posts from Social_Media/ folders and publishes them
via browser automation (no API keys needed)
"""

import sys, json
import urllib.request, urllib.error, urllib.parse
from datetime import datetime, date
from pathlib import Path

# Add Watchers dir to path so we can import the bots
sys.path.insert(0, str(Path(__file__).parent))
from linkedin_bot import post_to_linkedin
from facebook_bot import post_to_facebook

# ── Paths ──────────────────────────────────────────────────────────────────
VAULT      = Path(__file__).parent.parent
SOCIAL_DIR = VAULT / "Social_Media"
LOG_DIR    = VAULT / "Audit_Logs"
ENV_FILE   = VAULT / "MCP_Servers" / "linkedin-mcp" / ".env"
POSTED_LOG = LOG_DIR / f"social_posted_{date.today()}.json"

# ── Load .env manually (no dotenv dependency needed) ───────────────────────
def load_env(path: Path) -> dict:
    env = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            env[k.strip()] = v.strip()
    return env

ENV = load_env(ENV_FILE)

def get_env(key: str) -> str:
    v = ENV.get(key, "")
    return "" if v.startswith("YOUR_") else v


# ── HTTP helper ────────────────────────────────────────────────────────────
def http_post(url: str, data: dict, headers: dict = {}) -> dict:
    body = json.dumps(data).encode("utf-8")
    req  = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/json",
        **headers
    }, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return {"ok": True, "status": r.status, "body": json.loads(r.read())}
    except urllib.error.HTTPError as e:
        return {"ok": False, "status": e.code, "body": e.read().decode()}
    except Exception as ex:
        return {"ok": False, "error": str(ex)}

def http_get(url: str, headers: dict = {}) -> dict:
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return {"ok": True, "body": json.loads(r.read())}
    except urllib.error.HTTPError as e:
        return {"ok": False, "status": e.code, "body": e.read().decode()}
    except Exception as ex:
        return {"ok": False, "error": str(ex)}


# ── LinkedIn ───────────────────────────────────────────────────────────────
def post_linkedin(text: str) -> tuple[bool, str]:
    token = get_env("LINKEDIN_ACCESS_TOKEN")
    if not token:
        return False, "LINKEDIN_ACCESS_TOKEN not set"

    # Get profile URN
    profile = http_get(
        "https://api.linkedin.com/v2/userinfo",
        headers={"Authorization": f"Bearer {token}"}
    )
    if not profile["ok"]:
        return False, f"LinkedIn profile fetch failed: {profile}"

    author_id = profile["body"].get("sub", "")
    if not author_id:
        return False, "Could not get LinkedIn user ID"

    author_urn = f"urn:li:person:{author_id}"

    payload = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text},
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }
    result = http_post(
        "https://api.linkedin.com/v2/ugcPosts",
        payload,
        headers={
            "Authorization": f"Bearer {token}",
            "X-Restli-Protocol-Version": "2.0.0"
        }
    )
    if result.get("ok"):
        return True, f"LinkedIn post published (status {result['status']})"
    return False, f"LinkedIn error: {result}"


# ── Facebook ───────────────────────────────────────────────────────────────
def post_facebook(message: str, page_id: str) -> tuple[bool, str]:
    token = get_env("FACEBOOK_ACCESS_TOKEN")
    if not token:
        return False, "FACEBOOK_ACCESS_TOKEN not set"
    if not page_id or page_id.startswith("YOUR_"):
        return False, "Facebook page_id not set in post file"

    url = f"https://graph.facebook.com/v19.0/{page_id}/feed"
    result = http_post(url, {"message": message, "access_token": token})
    if result.get("ok"):
        return True, f"Facebook post published: {result['body']}"
    return False, f"Facebook error: {result}"


# ── Instagram ──────────────────────────────────────────────────────────────
def post_instagram(caption: str, image_url: str, ig_user_id: str) -> tuple[bool, str]:
    token = get_env("INSTAGRAM_ACCESS_TOKEN")
    if not token:
        return False, "INSTAGRAM_ACCESS_TOKEN not set"

    # Step 1: Create media container
    create_url = (
        f"https://graph.facebook.com/v19.0/{ig_user_id}/media"
        f"?image_url={urllib.parse.quote(image_url)}"
        f"&caption={urllib.parse.quote(caption)}"
        f"&access_token={token}"
    )
    req = urllib.request.Request(create_url, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            container = json.loads(r.read())
    except Exception as e:
        return False, f"Instagram container error: {e}"

    container_id = container.get("id")
    if not container_id:
        return False, f"Instagram no container id: {container}"

    # Step 2: Publish
    pub_url = (
        f"https://graph.facebook.com/v19.0/{ig_user_id}/media_publish"
        f"?creation_id={container_id}&access_token={token}"
    )
    req2 = urllib.request.Request(pub_url, method="POST")
    try:
        with urllib.request.urlopen(req2, timeout=15) as r:
            result = json.loads(r.read())
        return True, f"Instagram published: {result}"
    except Exception as e:
        return False, f"Instagram publish error: {e}"


# ── Log helpers ────────────────────────────────────────────────────────────
def load_posted() -> set:
    if POSTED_LOG.exists():
        return set(json.loads(POSTED_LOG.read_text()))
    return set()

def save_posted(posted: set):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    POSTED_LOG.write_text(json.dumps(list(posted), indent=2))

def audit(msg: str):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log = LOG_DIR / f"audit_{date.today()}.md"
    ts  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log, "a") as f:
        f.write(f"## [{ts}] SOCIAL_MEDIA\n\n{msg}\n\n---\n\n")


# ── Main ───────────────────────────────────────────────────────────────────
def run():
    print(f"\n=== Social Media Scheduler — {datetime.now().strftime('%Y-%m-%d %H:%M')} ===\n")
    posted    = load_posted()
    published = 0
    skipped   = 0
    errors    = 0

    platform_map = {
        "LinkedIn":  "linkedin",
        "Twitter":   "twitter",
        "Facebook":  "facebook",
        "Instagram": "instagram",
    }

    for folder_name, platform in platform_map.items():
        folder = SOCIAL_DIR / folder_name
        if not folder.exists():
            continue

        post_files = sorted(folder.glob("*.json"))
        if not post_files:
            print(f"[{folder_name}] No .json post files found — add files to Social_Media/{folder_name}/")
            continue

        print(f"[{folder_name}] {len(post_files)} file(s) found")

        for post_file in post_files:
            # Skip already posted
            if post_file.name in posted:
                print(f"  ✓ Already posted: {post_file.name}")
                skipped += 1
                continue

            # Read post
            try:
                post = json.loads(post_file.read_text(encoding="utf-8"))
            except Exception as e:
                print(f"  ✗ Cannot read {post_file.name}: {e}")
                errors += 1
                continue

            # Check schedule
            scheduled = post.get("scheduled_time")
            if scheduled:
                try:
                    if datetime.now() < datetime.strptime(scheduled, "%Y-%m-%d %H:%M"):
                        print(f"  ⏰ Not due yet: {post_file.name} (scheduled: {scheduled})")
                        continue
                except ValueError:
                    pass

            text = post.get("text", "")
            print(f"  → Publishing: {post_file.name}")

            # Publish
            if platform == "linkedin":
                ok, msg = post_to_linkedin(text)
            elif platform == "twitter":
                ok, msg = False, "Twitter not configured — add Twitter API keys to .env"
            elif platform == "facebook":
                ok, msg = post_to_facebook(text, post.get("page_id", ""))
            elif platform == "instagram":
                ok, msg = False, "Instagram automation coming soon"
            else:
                ok, msg = False, f"Unknown platform: {platform}"

            if ok:
                print(f"  ✅ {msg}")
                posted.add(post_file.name)
                audit(f"Posted to {folder_name}: {post_file.name}\n{msg}")
                published += 1
            else:
                print(f"  ❌ {msg}")
                audit(f"FAILED post to {folder_name}: {post_file.name}\nError: {msg}")
                errors += 1

        print()

    save_posted(posted)
    print(f"── Summary ──────────────────────────────")
    print(f"  Published : {published}")
    print(f"  Skipped   : {skipped} (already posted)")
    print(f"  Errors    : {errors}")
    print(f"─────────────────────────────────────────\n")


if __name__ == "__main__":
    run()
