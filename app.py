from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from PIL import Image
import cv2
import time
import os

# Folder monitorizat
FOLDER = r"C:\Users\Birou-tehnic\Desktop\addTextApp\photos"

# Datele camerei Hikvision RTSP
RTSP_URL = "rtsp://admin:Ifis_2022@86.123.51.16:55815/streaming/channels/101"

def captura_si_insereaza(cale_pozei):
    try:
        print("⏳ Aștept 10 secunde înainte de captura...")
        time.sleep(10)

        cap = cv2.VideoCapture(RTSP_URL)
        frame = None

        for i in range(50):
            ret, temp_frame = cap.read()
            if ret and temp_frame is not None and temp_frame.shape[0] > 0 and temp_frame.shape[1] > 0:
                frame = temp_frame
                print(f"✅ Cadru valid obținut la iteratia {i + 1}")
                break
            time.sleep(0.1)  # mică pauză pentru a da timp fluxului

        cap.release()

        if frame is None:
            print("❌ Nu am putut obține un cadru valid de la cameră.")
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        captura_pil = Image.fromarray(frame_rgb)

        poza = Image.open(cale_pozei)

        # Calculăm dimensiunile pentru captura: 1/5 din lățimea pozei principale
        new_width = poza.width // 5
        aspect_ratio = captura_pil.height / captura_pil.width
        new_height = int(new_width * aspect_ratio)

        captura_pil = captura_pil.resize((new_width, new_height))

        poz_x = poza.width - captura_pil.width - 10
        poz_y = poza.height - captura_pil.height - 10

        poza.paste(captura_pil, (poz_x, poz_y))
        poza.save(cale_pozei)

        print(f"✅ Captură inserată în poza: {cale_pozei}")

    except Exception as e:
        print(f"❌ Eroare la procesarea pozei: {e}")



class MyHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        if event.src_path.lower().endswith(('.png', '.jpg', '.jpeg')):
            time.sleep(0.5)  # Așteaptă completarea fișierului
            captura_si_insereaza(event.src_path)

if __name__ == "__main__":
    if not os.path.exists(FOLDER):
        print(f"⚠️ Folderul {FOLDER} nu există.")
        exit(1)

    observer = Observer()
    observer.schedule(MyHandler(), path=FOLDER, recursive=False)
    observer.start()
    print(f"📂 Monitorizare folder: {FOLDER}")
    print("⏳ Aștept imagini noi...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
