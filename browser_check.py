"""Optional end-to-end check: pip install playwright; install Chromium or set CHROMIUM_PATH."""
import os
from datetime import date,timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8000/'
today=date.today(); near=today+timedelta(days=2); later=today+timedelta(days=13)
with sync_playwright() as p:
    opts={'headless':True,'args':['--no-sandbox']}
    if os.getenv('CHROMIUM_PATH'): opts['executable_path']=os.environ['CHROMIUM_PATH']
    browser=p.chromium.launch(**opts); page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.on('dialog',lambda d:d.accept())
    page.goto(base)
    assert page.locator('#sample').count()==0
    def add(text):
        page.locator('#source').fill(text);page.locator('#run').click();page.wait_for_function("document.querySelector('#run').disabled===false")
    add(f'校園創新競賽活動報名。每組最多5人。報名截止：{near.isoformat()}。請上傳提案簡報。請完成組隊。')
    add(f'學生獎學金助學金申請。申請截止：{later.isoformat()}。請備妥成績單。')
    assert page.locator('#total').inner_text()=='2';assert page.locator('#urgent').inner_text()=='1';assert '分類分數' not in page.locator('body').inner_text()
    card=page.locator('article').filter(has_text='校園創新競賽');card.get_by_role('checkbox').first.check();assert '1/2' in card.inner_text()
    card.get_by_role('button',name='☆ 收藏').click();card.get_by_role('textbox',name='新增待辦').fill('核對報名資格');card.get_by_role('button',name='新增',exact=True).click();assert '1/3' in card.inner_text()
    page.reload();assert '1/3' in card.inner_text();assert '已收藏' in card.inner_text()
    page.locator('#search').fill('獎學金');assert page.locator('article').count()==1;page.locator('#search').fill('');page.locator('#status').select_option('star');assert page.locator('article').count()==1;page.locator('#status').select_option('all')
    with page.expect_download() as download: card.get_by_role('button',name='核對後匯出行事曆').click()
    assert 'BEGIN:VCALENDAR' in Path(download.value.path()).read_text()
    if os.getenv('SCREENSHOT_DIR'): page.screenshot(path=os.path.join(os.environ['SCREENSHOT_DIR'],'dashboard.png'),full_page=True)
    page.locator('#caltab').click()
    if near.month!=today.month: page.locator('#next').click()
    page.locator('#calendar .day').filter(has_text=str(near.day)).evaluate_all('(els)=>{const b=els.find(x=>x.firstChild.textContent==="'+str(near.day)+'");b.click()}')
    assert '校園創新競賽' in page.locator('#daydetail').inner_text()
    if os.getenv('SCREENSHOT_DIR'): page.screenshot(path=os.path.join(os.environ['SCREENSHOT_DIR'],'calendar.png'),full_page=True)
    page.locator('#listtab').click();card.get_by_role('button',name='標記已完成').click();assert page.locator('#completed').inner_text()=='1';assert page.locator('#urgent').inner_text()=='0'
    page.locator('#clear').click();assert page.locator('#total').inner_text()=='0';assert not errors,errors
    browser.close(); print('PASS: import, dashboard, deadline, tasks, favorites, persistence, search/filter, ICS, calendar, completion, clear; no page errors.')
