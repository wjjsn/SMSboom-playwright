from ultralytics import YOLO

if __name__ == '__main__':
    model=YOLO(r"yolo11l.pt")
    model.train(
        data="datasets/deepseek_captcha/data.yaml",   # 自带小数据集
        epochs=120,           # coco8 很小，20 轮够了
        imgsz=256,           # 输入尺寸
        batch=-1,             # 显存小可以降低
        device=0,            # GPU 0
        workers=0,
        cache="ram"
    )

    # 训练完成后的验证
    model.val()

    # 使用 best.pt 做一次预测测试
    model.predict(
        source="https://ultralytics.com/images/bus.jpg",
        model="runs/detect/train/weights/best.pt",
        save=True
    )