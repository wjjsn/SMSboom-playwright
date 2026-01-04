import os
import shutil
import random

dataset_root = r"datasets/xi_gua_shaung"
raw_dir = os.path.join(dataset_root, "images", "raw")

train_dir = os.path.join(dataset_root, "images", "train")
val_dir = os.path.join(dataset_root, "images", "val")

# 创建文件夹
os.makedirs(train_dir, exist_ok=True)
os.makedirs(val_dir, exist_ok=True)

# 获取所有 raw 图像
images = [f for f in os.listdir(raw_dir) if f.lower().endswith((".jpg",".png",".jpeg"))]

random.shuffle(images)
val_ratio = 0.2
val_count = int(len(images) * val_ratio)

val_imgs = images[:val_count]
train_imgs = images[val_count:]

def move_files(file_list, target_dir):
    for f in file_list:
        src = os.path.join(raw_dir, f)
        dst = os.path.join(target_dir, f)
        shutil.copy2(src, dst)

move_files(train_imgs, train_dir)
move_files(val_imgs, val_dir)

print(f"Train images: {len(train_imgs)}")
print(f"Val images: {len(val_imgs)}")
print("Done.")
