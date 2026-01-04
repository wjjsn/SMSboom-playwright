from playwright.sync_api import sync_playwright
import random
from tqdm import tqdm
import time
import sys

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False) # 调试阶段设为 False
    page = browser.new_page()
    page.goto("https://www.qianwen.com")
    time.sleep(random.random())

    page.get_by_role("button",name="登录").click()
    time.sleep(random.random())
    
    # page.locator('span[class="t-radio-button__label"]').get_by_text("手机").click()
    # page.wait_for_timeout(random.random())

    iframe=page.frame_locator("iframe[src*='passport.qianwen.com']")
    iframe.get_by_role("textbox", name="请输入手机号").fill(sys.argv[1])
    time.sleep(random.random())

    iframe.get_by_text("我已阅读并同意").click()
    
    count=1
    while True:
        iframe.get_by_role("link", name="获取验证码").click()
        print("第", count, "次发送验证码")
        count+=1
        wait_time=120+random.randint(1, 10)
        pbar = tqdm(total=wait_time)
        for i in range(wait_time):
            time.sleep(1)
            pbar.update(1)
        pbar.close()
