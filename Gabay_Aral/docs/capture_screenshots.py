"""Optional: capture real screenshots from the running local app.
Run the app first, then pip install playwright; python -m playwright install chromium.
From project root: python docs/capture_screenshots.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for name, size in [('desktop',{'width':1440,'height':900}),('mobile',{'width':390,'height':844})]:
        page=browser.new_page(viewport=size,device_scale_factor=1)
        page.goto('http://127.0.0.1:8000/')
        page.wait_for_function("!document.querySelector('#mode').innerText.includes('Connecting')")
        page.screenshot(path=str(ROOT/f'interface-{name}.png'),full_page=True)
        if name=='desktop':
            page.get_by_role('button',name='Understand a lesson').click()
            page.wait_for_selector('.message-row.assistant',timeout=90_000)
            page.screenshot(path=str(ROOT/'interface-chat.png'),full_page=True)
        page.close()
    browser.close()
print('Screenshots saved in docs/.')
