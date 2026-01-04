
from ultralytics import YOLO

if __name__ == '__main__':
    model=YOLO(r"C:\Users\wjjsn\Desktop\auto_browser\yolov11\yolo\runs\detect\train3\weights\best.pt")

    # 使用 best.pt 做一次预测测试
    model.predict(
        source=r"C:\Users\wjjsn\Desktop\auto_browser\yolov11\playwright\catch_captcha\deepseek_captcha\img",
        save=True,
        save_txt=True
    )