"""Drive the real app in a real browser and capture screenshots (CI only)."""
import os
import sys
import time

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8501"
OUT = "screenshots"
os.makedirs(OUT, exist_ok=True)

console_errors = []
failures = []


def step(name):
    print(f"\n=== {name} ===", flush=True)


def shot(page, name):
    path = os.path.join(OUT, f"{name}.png")
    page.screenshot(path=path, full_page=True)
    print(f"  screenshot -> {path}", flush=True)


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: console_errors.append(f"pageerror: {e}"))

    try:
        step("load app")
        page.goto(URL, wait_until="domcontentloaded", timeout=90000)
        page.wait_for_selector('[data-testid="stAppViewContainer"]', timeout=90000)
        page.wait_for_timeout(6000)          # let fonts + websocket settle
        shot(page, "01-landing")
        print("  title:", page.title(), flush=True)

        step("upload a document")
        page.set_input_files('input[type="file"]', "tests/sample.txt")
        page.wait_for_timeout(4000)
        shot(page, "02-file-selected")

        step("process documents")
        btn = page.locator('button:has-text("Process Documents")')
        btn.first.wait_for(state="visible", timeout=60000)
        btn.first.click()
        # first run downloads the embedding model; allow plenty of time
        page.wait_for_selector('text=Loaded Documents', timeout=300000)
        page.wait_for_timeout(3000)
        shot(page, "03-indexed")

        step("ask a question")
        box = page.locator('textarea[data-testid="stChatInputTextArea"]')
        if box.count() == 0:
            box = page.locator('[data-testid="stChatInput"] textarea')
        box.first.wait_for(state="visible", timeout=60000)
        box.first.fill("What is DocuChat AI and how does retrieval work?")
        box.first.press("Enter")

        # wait for the assistant bubble + latency caption
        page.wait_for_selector('text=chunks used', timeout=180000)
        page.wait_for_timeout(4000)
        shot(page, "04-answer")

        step("ask a follow-up")
        box.first.fill("What about the citations?")
        box.first.press("Enter")
        page.wait_for_timeout(15000)
        shot(page, "05-followup")

        body = page.inner_text("body")
        print("\n--- page text (trimmed) ---", flush=True)
        print(body[:2500], flush=True)

    except Exception as e:  # noqa: BLE001
        failures.append(f"{type(e).__name__}: {e}")
        print(f"\nFAILURE: {e}", flush=True)
        try:
            shot(page, "99-failure")
            with open(os.path.join(OUT, "page.html"), "w") as f:
                f.write(page.content())
        except Exception:  # noqa: BLE001
            pass
    finally:
        browser.close()

print("\n--- console errors ---", flush=True)
for c in console_errors[:20]:
    print(" ", c, flush=True)

if failures:
    print("\nRESULT: FAILED", flush=True)
    sys.exit(1)
print("\nRESULT: PASSED", flush=True)
