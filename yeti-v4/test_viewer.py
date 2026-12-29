"""Exercise the local HTML viewer in a temporary Chrome profile."""

from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(
        viewport={"width": 390, "height": 800}, reduced_motion="reduce"
    )
    page.goto(Path("Yeti V4 360.html").resolve().as_uri())
    toy = page.locator("#toy")
    for key, angle in [("side", 90), ("back", 180), ("front", 0)]:
        page.locator("#" + key).click()
        assert page.locator("#angle").inner_text() == f"{angle}°"
        toy.evaluate("el=>el.decode()")
        assert toy.evaluate("el=>el.naturalWidth") == 560
    assert page.evaluate("document.documentElement.scrollWidth<=390")
    page.mouse.move(240, 160)
    page.mouse.down()
    page.mouse.move(120, 160, steps=5)
    page.mouse.up()
    assert page.locator("#angle").inner_text() != "0°"
    page.locator("#front").click()
    page.keyboard.press("ArrowLeft")
    assert page.locator("#angle").inner_text() == "355°"
    page.locator("#play").click()
    page.wait_for_function("document.querySelector('#angle').innerText!='355°'")
    page.locator("#play").click()
    browser.close()
print("Viewer controls passed")
