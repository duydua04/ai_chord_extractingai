import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

# Đường dẫn (bạn có thể thay đổi tùy ý)
IN_DIR = "data/unlabeled/fma_small"
OUT_DIR = "data/unlabeled/fma_formatted"

# Tạo thư mục đầu ra
os.makedirs(OUT_DIR, exist_ok=True)

def convert_audio(mp3_path):
    """
    Sử dụng FFmpeg để chuyển đổi audio:
    - Sample rate: 22050Hz (-ar 22050)
    - Channel: Mono (-ac 1)
    - Codec: mp3 (-c:a libmp3lame)
    """
    # Lấy tên file gốc (ví dụ: 000002.mp3)
    filename = os.path.basename(mp3_path)
    out_path = os.path.join(OUT_DIR, filename)
    
    # Bỏ qua nếu đã tồn tại
    if os.path.exists(out_path):
        return
        
    cmd = [
        "ffmpeg", "-i", mp3_path,
        "-ar", "22050", "-ac", "1",
        "-c:a", "libmp3lame", "-q:a", "2",
        out_path,
        "-loglevel", "error", "-y"
    ]
    
    # Thực thi lệnh ffmpeg
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Lỗi khi convert file {filename}: {e}")

def main():
    print(f"Đang tìm các file .mp3 trong {IN_DIR}...")
    mp3_files = []
    for root, _, files in os.walk(IN_DIR):
        for f in files:
            if f.endswith(".mp3"):
                mp3_files.append(os.path.join(root, f))
                
    print(f"Đã tìm thấy {len(mp3_files)} files. Bắt đầu convert...")
    
    # Sử dụng ThreadPoolExecutor để convert song song (ví dụ: 4 luồng)
    # Giúp quá trình chạy nhanh hơn rất nhiều
    with ThreadPoolExecutor(max_workers=4) as executor:
        # Bạn có thể dùng tqdm thay thế list() nếu đã cài đặt tqdm để hiển thị thanh tiến trình
        # ví dụ: list(tqdm(executor.map(convert_audio, mp3_files), total=len(mp3_files)))
        for i, _ in enumerate(executor.map(convert_audio, mp3_files), 1):
            if i % 500 == 0:
                print(f"Đã xử lý {i}/{len(mp3_files)} files...")
                
    print(f"Hoàn tất! Dữ liệu mới đã được lưu tại {OUT_DIR}.")

if __name__ == "__main__":
    main()
