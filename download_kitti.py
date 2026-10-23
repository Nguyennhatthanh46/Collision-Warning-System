"""
Script tự động tải và giải nén bộ dữ liệu chuẩn KITTI từ máy chủ chính thức của KITTI (Amazon S3).
- Mặc định: Tải bộ dữ liệu KITTI 3D Detection (12 GB) vào data/kitti/
- Tuỳ chọn --demo: Tải chuỗi video raw KITTI 2011_09_26_drive_0001_sync (437 MB) vào data/kitti_raw/
- Tuỳ chọn --all: Tải toàn bộ cả bộ 3D Detection và Video Demo
"""

import os
import sys
import argparse
import zipfile
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
KITTI_DIR = PROJECT_ROOT / "data" / "kitti"
KITTI_RAW_DIR = PROJECT_ROOT / "data" / "kitti_raw"

# Đường dẫn tải trực tiếp từ máy chủ chính thức của KITTI (Public S3 bucket)
DETECTION_FILES = {
    "data_object_calib.zip": "https://s3.eu-central-1.amazonaws.com/avg-kitti/data_object_calib.zip",
    "data_object_label_2.zip": "https://s3.eu-central-1.amazonaws.com/avg-kitti/data_object_label_2.zip",
    "data_object_image_2.zip": "https://s3.eu-central-1.amazonaws.com/avg-kitti/data_object_image_2.zip",
}

RAW_DEMO_FILES = {
    "2011_09_26_drive_0001_sync.zip": "https://s3.eu-central-1.amazonaws.com/avg-kitti/raw_data/2011_09_26_drive_0001/2011_09_26_drive_0001_sync.zip",
}

def download_progress(block_num, block_size, total_size):
    downloaded = block_num * block_size
    percent = downloaded / total_size * 100 if total_size > 0 else 0
    sys.stdout.write(f"\r  -> Tiến độ: {downloaded / (1024**2):.1f} MB / {total_size / (1024**2):.1f} MB ({percent:.1f}%)")
    sys.stdout.flush()

def download_and_extract(files_dict, target_dir):
    target_dir.mkdir(parents=True, exist_ok=True)
    for filename, url in files_dict.items():
        zip_path = target_dir / filename
        
        # Kiểm tra xem dữ liệu đã tồn tại hay chưa
        if "calib" in filename:
            check_folder = target_dir / "training" / "calib"
        elif "label" in filename:
            check_folder = target_dir / "training" / "label_2"
        elif "image_2" in filename:
            check_folder = target_dir / "training" / "image_2"
        elif "drive_0001" in filename:
            check_folder = target_dir / "2011_09_26" / "2011_09_26_drive_0001_sync"
        else:
            check_folder = target_dir / Path(filename).stem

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

        print(f"📦 Đang giải nén {filename} vào {target_dir} ...")
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(target_dir)
            print(f"✅ Giải nén thành công.")
            
            # Xóa file zip để tiết kiệm dung lượng đĩa
            if zip_path.exists():
                os.remove(zip_path)
                print(f"🧹 Đã dọn dẹp file nén {filename}.")
        except Exception as e:
            print(f"❌ Lỗi khi giải nén {filename}: {e}")

def main():
    parser = argparse.ArgumentParser(description="KITTI Dataset Downloader (Official KITTI Server)")
    parser.add_argument("--demo", action="store_true", help="Chỉ tải video raw KITTI hành trình để chạy demo offline (437 MB)")
    parser.add_argument("--all", action="store_true", help="Tải cả bộ Detection (12 GB) và chuỗi Video Demo raw (437 MB)")
    args = parser.parse_args()

    print("=" * 65)
    print("🚗 TỰ ĐỘNG TẢI DỮ LIỆU KITTI TỪ SERVER CHÍNH THỨC (AWS S3)")
    print("=" * 65)

    if args.demo:
        print(f"🎯 Chế độ: Tải chuỗi dữ liệu Video Demo Raw -> {KITTI_RAW_DIR}")
        download_and_extract(RAW_DEMO_FILES, KITTI_RAW_DIR)
        print("\n🎉 Hoàn tất chuẩn bị dữ liệu Video Demo!")
    elif args.all:
        print(f"🎯 Chế độ: Tải toàn bộ Detection Dataset & Video Demo Raw")
        download_and_extract(DETECTION_FILES, KITTI_DIR)
        download_and_extract(RAW_DEMO_FILES, KITTI_RAW_DIR)
        print("\n🎉 Hoàn tất chuẩn bị toàn bộ dữ liệu!")
        print("Tiếp theo, hãy chạy: python global_data_split.py")
    else:
        print(f"🎯 Chế độ: Tải bộ KITTI 3D Detection Benchmark -> {KITTI_DIR}")
        download_and_extract(DETECTION_FILES, KITTI_DIR)
        print("\n🎉 Hoàn tất chuẩn bị dữ liệu KITTI Detection!")
        print("Tiếp theo, hãy chạy lệnh chia tập dữ liệu:")
        print("   python global_data_split.py")
        print("\n(Gợi ý: Nếu cần dữ liệu video raw để chạy demo, hãy dùng thêm: python download_kitti.py --demo)")

if __name__ == "__main__":
    main()
