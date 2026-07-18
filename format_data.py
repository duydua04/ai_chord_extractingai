import os
import subprocess
import shutil

# Đường dẫn
RAW_DIR = "data/raw/McGill-Billboard/annotations/annotations"
OUT_AUDIO_DIR = "data/labeled/audio"
OUT_LABEL_DIR = "data/labeled/chordlab"

# Tạo thư mục đầu ra nếu chưa có
os.makedirs(OUT_AUDIO_DIR, exist_ok=True)
os.makedirs(OUT_LABEL_DIR, exist_ok=True)

def process_data():
    # Lấy danh sách các thư mục (0003, 0004, 0006...)
    for folder_name in os.listdir(RAW_DIR):
        folder_path = os.path.join(RAW_DIR, folder_name)
        
        if not os.path.isdir(folder_path):
            continue
            
        m4a_file = os.path.join(folder_path, "audio.m4a")
        # Chọn majmin7.lab (hợp âm 7) để phong phú hơn, hoặc bạn có thể đổi thành majmin.lab
        lab_file = os.path.join(folder_path, "majmin7.lab") 
        
        out_mp3 = os.path.join(OUT_AUDIO_DIR, f"{folder_name}.mp3")
        out_lab = os.path.join(OUT_LABEL_DIR, f"{folder_name}.lab")

        # 1. Chuyển đổi và copy Audio bằng FFmpeg (Ép về 22050Hz, mono)
        if os.path.exists(m4a_file) and not os.path.exists(out_mp3):
            print(f"Đang convert audio: {folder_name}...")
            # Lệnh: ffmpeg -i input.m4a -ar 22050 -ac 1 -c:a libmp3lame -q:a 2 output.mp3
            cmd = [
                "ffmpeg", "-i", m4a_file,
                "-ar", "22050", "-ac", "1",
                "-c:a", "libmp3lame", "-q:a", "2",
                out_mp3,
                "-loglevel", "error", "-y"
            ]
            subprocess.run(cmd)
            
        # 2. Copy file nhãn
        if os.path.exists(lab_file) and not os.path.exists(out_lab):
            shutil.copy2(lab_file, out_lab)

if __name__ == "__main__":
    print("Bắt đầu xử lý dữ liệu...")
    process_data()
    print("Hoàn tất! Dữ liệu đã sẵn sàng.")
