import sys, threading, tempfile, os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from studio import web
from studio.projects import Projects
with tempfile.TemporaryDirectory() as d,patch.object(web,'store',lambda:Projects(d)):
    server=ThreadingHTTPServer(('127.0.0.1',0),web.Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('MAY_CHROMIUM_BIN'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':1360,'height':900}); page.on('dialog',lambda d:d.accept())
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.locator('#timeline .clip').first.wait_for()
            assert page.locator('#timeline .clip').count()==8
            page.locator('#newProject').click();page.locator('#title').fill('Kiểm thử editor');page.locator('#line').fill('Một cảnh');page.locator('#add').click()
            assert page.locator('#timeline .clip').count()==2
            page.locator('#undo').click();assert page.locator('#timeline .clip').count()==1
            page.locator('#redo').click();assert page.locator('#timeline .clip').count()==2
            page.locator('#storeProject').click();page.wait_for_function("document.querySelector('#saveState').textContent==='Đã lưu'")
            saved=page.locator('#projectPicker').input_value();assert saved
            page.locator('#newProject').click();page.locator('#projectPicker').select_option(saved)
            page.wait_for_function("document.querySelector('#title').value==='Kiểm thử editor'")
            assert page.locator('#timeline .clip').count()==2
            assert not errors,errors
            browser.close()
    finally:server.shutdown();server.server_close()
print('Browser real DOM: timeline/add/undo/redo/save/open PASS')
