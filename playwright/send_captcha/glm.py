from playwright.sync_api import sync_playwright
import random
from tqdm import tqdm
import time
import sys
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False) # 调试阶段设为 False
    page = browser.new_page()
    page.goto("https://open.bigmodel.cn/")
    time.sleep(random.random()+1)

    if page.get_by_role("button", name="Close").count() > 0:
        page.get_by_role("button", name="Close").click()

    page.get_by_role("button",name="登录 / 注册").click()
    time.sleep(random.random())

    page.get_by_role("textbox", name="请输入手机号").fill(sys.argv[1])
    time.sleep(random.random())
    
    count=1
    while True:
        page.get_by_role("button", name="获取验证码").click()
        print("第", count, "次发送验证码")
        count+=1
        wait_time=120+random.randint(1, 10)
        pbar = tqdm(total=wait_time)
        for i in range(wait_time):
            time.sleep(1)
            pbar.update(1)
        pbar.close()
