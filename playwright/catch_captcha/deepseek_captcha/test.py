from playwright.sync_api import sync_playwright
import cv2
# import base64
import numpy as np
from pathlib import Path
from tqdm import tqdm
import time

output_dir = Path("run")
output_dir.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False) # 调试阶段设为 False
    page = browser.new_page()
    page.goto("https://chat.deepseek.com")
    
    page.get_by_placeholder("请输入手机号").fill("13888888888")
    page.get_by_role("button", name="发送验证码").click()
    
    count=0
    pbar = tqdm(total=200)
    while(count<200):
        screenshot_bytes = page.locator('.shumei_captcha_loaded_img_bg').screenshot()
        nparr = np.frombuffer(screenshot_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        save_path = output_dir / f"captcha{count}.png"
        cv2.imwrite(str(save_path), img)
        page.locator('div[class="ds-icon-button ds-icon-button--m ds-icon-button--sizing-container"]').click()
        count+=1
        pbar.update(1)
    pbar.close()

    # page.wait_for_timeout(50000)