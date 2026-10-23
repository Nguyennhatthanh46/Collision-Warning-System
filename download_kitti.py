"""
Script tự động tải và giải nén bộ dữ liệu chuẩn KITTI 3D Object Detection
từ máy chủ chính thức của KITTI (Amazon S3).
Dữ liệu sẽ được lưu vào: data/kitti/
"""

import os
import sys
import zipfile
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
KITTI_DIR = PROJECT_ROOT / "data" / "kitti"

# Đường dẫn tải trực tiếp từ máy chủ chính thức của KITTI (Public S3 bucket)
FILES = {
    "data_object_calib.zip": "https://s3.eu-central-1.amazonaws.com/avg-kitti/data_object_calib.zip",
    "data_object_label_2.zip": "https://s3.eu-central-1.amazonaws.com/avg-kitti/data_object_label_2.zip",
    "data_object_image_2.zip": "https://s3.eu-central-1.amazonaws.com/avg-kitti/data_object_image_2.zip",
}

def download_progress(block_num, block_size, total_size):
    downloaded = block_num * block_size
    percent = downloaded / total_size * 100 if total_size > 0 else 0
    sys.stdout.write(f"\r  -> Tiến độ: {downloaded / (1024**2):.1f} MB / {total_size / (1024**2):.1f} MB ({percent:.1f}%)")
    sys.stdout.flush()

def main():
    KITTI_DIR.mkdir(parents=True, exist_ok=True)
    print("=" * 65)
    print("🚗 TỰ ĐỘNG TẢI DỮ LIỆU KITTI 3D DETECTION TỪ SERVER CHÍNH THỨC")
    print(f"Thư mục đích: {KITTI_DIR}")
    print("=" * 65)

    for filename, url in FILES.items():
        zip_path = KITTI_DIR / filename
        
        # Kiểm tra xem dữ liệu đã được giải nén từ trước hay chưa
        if "calib" in filename:
            check_folder = KITTI_DIR / "training" / "calib"
        elif "label" in filename:
            check_folder = KITTI_DIR / "training" / "label_2"
        else:
            check_folder = KITTI_DIR / "training" / "image_2"

        if check_folder.exists() and any(check_folder.iterdir()):
            print(f"\n✅ Thư mục {check_folder.name} đã tồn tại và có dữ liệu, bỏ qua {filename}.")
            continue

        if not zip_path.exists():
            print(f"\n⬇️ Đang tải {filename}...")
            try:
                urllib.request.urlretrieve(url, zip_path, download_progress)
                print(f"\n✅ Đã tải xong {filename}.")
            except Exception as e:
                print(f"\n❌ Lỗi khi tải {filename}: {e}")
                print(f"Bạn có thể tải thủ công tại link: {url}")
                continue

        print(f"📦 Đang giải nén {filename} vào data/kitti/ ...")
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(KITTI_DIR)
            print(f"✅ Giải nén thành công.")
            
            # Xóa file zip để tiết kiệm dung lượng đĩa
            if zip_path.exists():
                os.remove(zip_path)
                print(f"🧹 Đã dọn dẹp file nén {filename}.")
        except Exception as e:
            print(f"❌ Lỗi khi giải nén {filename}: {e}")

    print("\n" + "=" * 65)
    print("🎉 Hoàn tất chuẩn bị dữ liệu KITTI!")
    print("Tiếp theo, hãy chạy lệnh chia tập dữ liệu:")
    print("   python global_data_split.py")
    print("=" * 65)

if __name__ == "__main__":
    main()
