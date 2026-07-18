import cv2
import os
import shutil

# ========== 配置参数，自己修改 ==========
VIDEO_PATH = "video.mp4"    # 你的视频路径
FRAME_FOLDER = "all_frames"  # 原始帧存放
CROP_FOLDER = "book_pages"   # 最终裁好的书页
CROP_W, CROP_H = 1920, 1080   # 书页宽高
OFFSET_X, OFFSET_Y = 0, 0   # 书页左上角偏移
SIMILAR_THRESHOLD = 0.03     # 重复画面判定阈值，越小越严格
FRAME_INTERVAL = 60           # 每隔多少帧取一张，减少重复
# ========================================

# 创建文件夹，如果存在则删除重建
def create_dir(path):
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(path)

# 计算两张图像的差异度
def calc_diff(img1, img2):
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(gray1, gray2)
    return cv2.sumElems(diff)[0] / (diff.shape[0]*diff.shape[1]*255)

# 1. 提取视频帧
create_dir(FRAME_FOLDER)
cap = cv2.VideoCapture(VIDEO_PATH)
idx = 0
save_idx = 0
last_img = None

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    idx += 1
    if idx % FRAME_INTERVAL != 0:
        continue
    
    # 裁剪书页区域
    h, w = frame.shape[:2]
    crop = frame[OFFSET_Y:OFFSET_Y+CROP_H, OFFSET_X:OFFSET_X+CROP_W]
    
    # 过滤重复画面
    if last_img is not None:
        diff = calc_diff(crop, last_img)
        if diff < SIMILAR_THRESHOLD:
            continue
    last_img = crop.copy()
    
    save_path = os.path.join(FRAME_FOLDER, f"frame_{save_idx:04d}.png")
    cv2.imwrite(save_path, crop)
    save_idx += 1
cap.release()

# 2. 把裁好图复制到输出文件夹
create_dir(CROP_FOLDER)
for file in sorted(os.listdir(FRAME_FOLDER)):
    src = os.path.join(FRAME_FOLDER, file)
    dst = os.path.join(CROP_FOLDER, file)
    shutil.copy(src, dst)

print(f"完成！共提取 {save_idx} 张书页，保存在 {CROP_FOLDER}")