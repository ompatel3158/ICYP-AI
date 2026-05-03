from playwright.sync_api import sync_playwright
import config
import os
import requests
from urllib.parse import urlparse

try:
    from playwright_stealth import stealth_sync
except Exception:
    stealth_sync = None

# We must ensure playwright downloads and caches browsers to B:\
# Default playwright path can't be easily changed in Python without env var
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = os.path.join(config.CACHE_DIR, "playwright")

def web_search(query):
    """Fallback search mechanism when PyAutoGUI is too slow"""
    try:
        response = requests.get(f"https://html.duckduckgo.com/html/?q={query}", timeout=10)
        # Parse basic titles or use a real API
        return f"Fetched duckduckgo.com query {query}. HTML len: {len(response.text)}"
    except Exception as e:
        return f"Search failed: {e}"


def _is_safe_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ["http", "https"] and bool(parsed.netloc)
    except Exception:
        return False


def _new_persistent_context(playwright):
    return playwright.chromium.launch_persistent_context(
        user_data_dir=config.PLAYWRIGHT_PROFILE_DIR,
        headless=False,
        viewport={"width": 1366, "height": 768},
        accept_downloads=False,
        record_video_dir=config.TEMP_DIR,
    )

def access_other_ai(url, prompt):
    """Use Playwright with persistent workspace profile to interact with web AIs."""
    if not _is_safe_url(url):
        return "Rejected URL. Provide a valid http or https URL."

    with sync_playwright() as p:
        context = _new_persistent_context(p)
        page = context.new_page()
        if stealth_sync:
            stealth_sync(page)
        
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            # This is generic - specific AIs need specific selectors
            if "chatgpt.com" in url or "claude.ai" in url:
                print(f"Agent interacting with external AI at {url}")
                input_selector = (
                    "textarea#prompt-textarea, "
                    "textarea[data-id='root'], "
                    "textarea, "
                    "div[contenteditable='true']"
                )
                locator = page.locator(input_selector).first
                locator.wait_for(timeout=20000)
                locator.click()
                locator.fill(prompt)
                locator.press("Enter")
                page.wait_for_timeout(5000)
                # Assuming generic response fetch
                result = page.inner_text("body")
                return f"Result from {url}: " + result[:500] # truncate
            else:
                result = page.inner_text("body")
                return f"Fetched content preview from {url}: {result[:500]}"
        except Exception as e:
            return f"External AI access failed for {url}: {e}. You may need to login manually in the opened browser profile."
        finally:
            context.close()
