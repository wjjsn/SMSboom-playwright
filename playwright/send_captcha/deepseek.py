from playwright.sync_api import sync_playwright
import random
from tqdm import tqdm
import time
import sys
from ultralytics import YOLO
import cv2
import numpy as np
import re

def get_main_color(image_roi):
    """
    使用 K-Means 聚类获取图像区域的主颜色 (BGR)
    """
    if image_roi.size == 0:
        return [0, 0, 0]
    
    # 将 BGR 转换为 RGB 方便后续颜色匹配逻辑
    image_rgb = cv2.cvtColor(image_roi, cv2.COLOR_BGR2RGB)
    pixels = image_rgb.reshape((-1, 3)).astype(np.float32)

    # 定义 K-Means 参数
    k = 1
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    
    # 返回主颜色（RGB 格式）
    return centers[0].astype(int)

def is_color_match(target_color_name, detected_rgb):
    # 将单点 RGB 转为 HSV
    rgb_pixel = np.uint8([[detected_rgb]])
    hsv_pixel = cv2.cvtColor(rgb_pixel, cv2.COLOR_RGB2HSV)[0][0]
    h, s, v = hsv_pixel

    # 定义常用颜色 H 轴范围 (OpenCV 中 H 范围是 0-180)
    color_ranges = {
        "红": (h < 10 or h > 156),
        "绿": (35 < h < 85),
        "蓝": (100 < h < 124),
        "黄": (26 < h < 34),
        "紫": (125 < h < 155)
    }
    return color_ranges.get(target_color_name, False)

def find_target_coordinates(results, img, target_obj, target_color, target_degree):
    candidates = []

    for r in results:
        for box in r.boxes:
            # 获取原始坐标 tensor
            raw_box = box.xyxy[0] 
            # 转换为浮点数并解包
            x1, y1, x2, y2 = raw_box.tolist()
            cls_name = r.names[int(box.cls[0])]
            
            # 1. 物体名称匹配
            if target_obj not in cls_name and cls_name not in target_obj:
                continue
                
            # 2. 颜色提取 (ROI 裁剪需要整数)
            roi = img[int(y1):int(y2), int(x1):int(x2)]
            main_rgb = get_main_color(roi)
            
            # 3. 颜色匹配判断
            if is_color_match(target_color, main_rgb):
                area = (x2 - x1) * (y2 - y1)
                candidates.append({
                    'coords': (x1, y1, x2, y2), # 存储为元组
                    'area': area
                })

    if not candidates:
        return None

    # 4. 根据程度（大小）排序
    if target_degree == "小":
        candidates.sort(key=lambda x: x['area'])
    else:  # "大"
        candidates.sort(key=lambda x: x['area'], reverse=True)

    # 返回最符合条件的 (x1, y1, x2, y2) 元组
    return candidates[0]['coords']

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False) # 调试阶段设为 False
    page = browser.new_page()
    page.goto("https://chat.deepseek.com")
    model=YOLO(r"playwright\send_captcha\deepseek.pt")
    time.sleep(random.random())

    page.get_by_role("textbox",name="请输入手机号").fill(sys.argv[1])
    time.sleep(random.random())
    
    count=1
    while True:
        page.get_by_role("button", name="发送验证码").click()
        screenshot_bytes = page.locator('.shumei_captcha_loaded_img_bg').screenshot()
        nparr = np.frombuffer(screenshot_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # 使用 best.pt 做一次预测测试
        result = model.predict(source=img)
        for r in result:
            # 遍历每个检测到的框
            for box in r.boxes:
                x1, y1, x2, y2 = box.xyxy[0] # 获取坐标
                conf = box.conf[0]           # 获取置信度
                cls = box.cls[0]             # 获取类别索引
                print(f"物体: {r.names[int(cls)]}, 置信度: {conf:.2f}")

        text=page.locator('div[class="shumei_captcha_slide_tips"]').inner_text()
        match = re.match(r"点击图中最(?P<degree>.+?)的(?P<color>.+?)色(?P<object>.+)", text)
        if match:
            degree = match.group('degree')  # "小"
            color = match.group('color')    # "蓝"
            obj = match.group('object')     # "球体"
            print(f"程度: {degree}, 颜色: {color}, 物体: {obj}")

            target_pos = find_target_coordinates(
            result, 
            img, 
            target_obj=obj, 
            target_color=color, 
            target_degree=degree
        )

            if target_pos is not None:
                x1, y1, x2, y2 = target_pos
                print(f"找到目标坐标: {target_pos}")
                center_x = (x1 + x2) / 2
                center_y = (y1 + y2) / 2
                page.locator('.shumei_captcha_loaded_img_bg').click(
                    position={"x": center_x, "y": center_y}
                )
            else:
                raise ValueError("未找到符合条件的目标")
        else:
            raise ValueError("无法解析提示文本")


        print("第", count, "次发送验证码")
        count+=1
        wait_time=120+random.randint(1, 10)
        pbar = tqdm(total=wait_time)
        for i in range(wait_time):
            time.sleep(1)
            pbar.update(1)
        pbar.close()
