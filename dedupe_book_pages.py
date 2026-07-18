import os
import cv2
import shutil
import argparse
import numpy as np


def calculate_diff_percent(img1, img2):
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    
    if gray1.shape != gray2.shape:
        gray2 = cv2.resize(gray2, (gray1.shape[1], gray1.shape[0]))
    
    diff = cv2.absdiff(gray1, gray2)
    diff_percent = np.mean(diff) / 255.0
    return diff_percent


def is_duplicate(img, kept_images, diff_threshold=0.05, debug=False):
    for i, kept_img in enumerate(kept_images):
        diff_percent = calculate_diff_percent(img, kept_img)
        if debug:
            print(f"  与page_{i+1:04d}: 差异率={diff_percent:.4f}")
        if diff_percent < diff_threshold:
            return True
    return False


def dedupe(src_dir, dst_dir, diff_threshold=0.05, debug=False):
    if not os.path.exists(src_dir):
        raise SystemExit(f"源目录不存在: {src_dir}")
    if os.path.exists(dst_dir):
        shutil.rmtree(dst_dir)
    os.makedirs(dst_dir)

    files = [f for f in sorted(os.listdir(src_dir)) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    kept_images = []
    saved = 0

    for fn in files:
        path = os.path.join(src_dir, fn)
        img = cv2.imread(path)
        if img is None:
            print(f"警告: 无法读取 {fn}")
            continue
        
        if debug:
            print(f"\n处理: {fn} (大小: {img.shape})")
        
        if not is_duplicate(img, kept_images, diff_threshold, debug):
            kept_images.append(img)
            saved += 1
            out_name = f"page_{saved:04d}.png"
            out_path = os.path.join(dst_dir, out_name)
            cv2.imwrite(out_path, img)
            if debug:
                print(f"  保留 -> {out_name}")
        elif debug:
            print(f"  重复，跳过")

    return saved, len(files)


def main():
    parser = argparse.ArgumentParser()
    # parser.add_argument('--src', default='book_pages', 
    #                     help='源目录')
    # parser.add_argument('--dst', default='book_pages_clean',
    #                     help='输出目录')
    parser.add_argument('--src', default='book_pages_segmented', 
                        help='源目录')
    parser.add_argument('--dst', default='book_pages_segmented_clean',
                        help='输出目录')
    parser.add_argument('--diff-threshold', type=float, default=0.15,
                        help='差异率阈值，越小越严格，范围0-1，默认0.2')
    parser.add_argument('--debug', action='store_true', 
                        help='显示调试信息')
    args = parser.parse_args()

    print(f"源目录: {args.src}")
    print(f"输出目录: {args.dst}")
    print(f"差异率阈值: {args.diff_threshold}")
    print("-" * 50)

    saved, total = dedupe(args.src, args.dst, args.diff_threshold, args.debug)
    print("-" * 50)
    print(f"总图片: {total}, 去重后保留: {saved}")


if __name__ == '__main__':
    main()