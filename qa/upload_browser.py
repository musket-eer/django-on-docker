"""Independent browser acceptance checks; run on a fresh candidate checkout."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

out = Path(os.environ.get("QA_OUTPUT", "qa-evidence"))
out.mkdir(parents=True, exist_ok=True)
url = "http://127.0.0.1:8000/upload"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    assert page.goto(url).status == 200
    expect(page.get_by_label("File", exact=True)).to_be_visible()
    page.screenshot(path=out / "01-upload-ready.png")
    # Native validation is deliberately bypassed to exercise the server guard.
    page.locator("#image-file").evaluate("(el) => el.removeAttribute('required')")
    with page.expect_navigation() as result:
        page.get_by_role("button", name="Upload file").click()
    assert result.value.status == 400
    expect(page.get_by_role("alert")).to_have_text("Choose a non-empty file to upload.")
    expect(page.locator("#image-file")).to_have_attribute("aria-describedby", "upload-error")
    expect(page.locator("#image-file")).to_have_attribute("aria-invalid", "true")
    page.screenshot(path=out / "02-missing-file-recovered.png")
    page.get_by_label("File", exact=True).set_input_files({"name": "empty.txt", "mimeType": "text/plain", "buffer": b""})
    with page.expect_navigation() as result:
        page.get_by_role("button", name="Upload file").click()
    assert result.value.status == 400
    expect(page.get_by_role("alert")).to_be_visible()
    page.screenshot(path=out / "03-zero-byte-recovered.png")
    page.get_by_label("File", exact=True).set_input_files({"name": "pilot.txt", "mimeType": "text/plain", "buffer": b"verified payload"})
    with page.expect_navigation() as result:
        page.get_by_role("button", name="Upload file").click()
    assert result.value.status == 200
    expect(page.get_by_role("status")).to_contain_text("File uploaded successfully")
    link = page.get_by_role("link", name="View uploaded file").get_attribute("href")
    assert page.request.get("http://127.0.0.1:8000" + link).body() == b"verified payload"
    page.screenshot(path=out / "04-success-and-retry.png")
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(url)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=out / "05-mobile-upload.png")
    print("PASS: A1 labelled input; A2 missing file 400; A3 zero-byte 400; A4 retry and exact bytes; A5 accessibility association and mobile fit")
    browser.close()
