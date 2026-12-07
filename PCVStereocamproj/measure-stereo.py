import os
import cv2
import numpy as np

# ==========================================
# KONFIGURASI
# ==========================================
CALIB_DIR = "Calibrationdata"
SQUARE_SIZE_MM = 25.0     # Referensi kalibrasi (25 mm)

SOURCE_MODE = "video"     # "video" (utama sesuai ketentuan) atau "camera" (uji live)
VIDEO_PATH = "videos/rekaman_stereo.mp4"
CAM_INDEX = 0
SPLIT_MODE = "horizontal" # "horizontal" atau "vertical"

# Faktor skala jika T pada kalibrasi memakai satuan selain mm (misal cm -> 10.0, m -> 1000.0)
TRANSLATION_TO_MM_SCALE = 1.0

# State seleksi ROI menggunakan mouse
roi_state = {
    "drawing": False,
    "start": None,
    "end": None,
    "bbox": None,       # (x1, y1, x2, y2) pada koordinat rect_l asli
    "target_name": "OBJEK",  # Tekan '1' untuk SUBJEK, '2' untuk OBJEK
    "scale_disp": 0.5,
}


def mouse_callback(event, x, y, flags, param):
    s = roi_state["scale_disp"]
    ox = int(round(x / s))
    oy = int(round(y / s))

    if event == cv2.EVENT_LBUTTONDOWN:
        roi_state["drawing"] = True
        roi_state["start"] = (ox, oy)
        roi_state["end"] = (ox, oy)
    elif event == cv2.EVENT_MOUSEMOVE and roi_state["drawing"]:
        roi_state["end"] = (ox, oy)
    elif event == cv2.EVENT_LBUTTONUP:
        roi_state["drawing"] = False
        roi_state["end"] = (ox, oy)
        x1, y1 = roi_state["start"]
        x2, y2 = roi_state["end"]
        xa, xb = sorted((max(0, x1), max(0, x2)))
        ya, yb = sorted((max(0, y1), max(0, y2)))
        if (xb - xa) > 5 and (yb - ya) > 5:
            roi_state["bbox"] = (xa, ya, xb, yb)


def load_calibration(calib_dir):
    calib = {}
    required = ["K_l", "T", "map_l_x", "map_l_y", "map_r_x", "map_r_y"]
    for key in required:
        path = os.path.join(calib_dir, f"{key}.npy")
        if not os.path.exists(path):
            raise FileNotFoundError(f"File kalibrasi tidak ditemukan: {path}")
        calib[key] = np.load(path)

    q_path = os.path.join(calib_dir, "Q.npy")
    if os.path.exists(q_path):
        calib["Q"] = np.load(q_path)
    return calib


def split_stereo_frame(frame, mode="horizontal"):
    h, w = frame.shape[:2]
    if mode == "horizontal":
        return frame[:, : w // 2], frame[:, w // 2 :]
    if mode == "vertical":
        return frame[: h // 2, :], frame[h // 2 :, :]
    raise ValueError("SPLIT_MODE harus 'horizontal' atau 'vertical'.")


def create_sgbm():
    num_disp = 128  # Harus kelipatan 16
    block_size = 5
    return cv2.StereoSGBM_create(
        minDisparity=0,
        numDisparities=num_disp,
        blockSize=block_size,
        P1=8 * 3 * block_size ** 2,
        P2=32 * 3 * block_size ** 2,
        disp12MaxDiff=1,
        uniquenessRatio=10,
        speckleWindowSize=100,
        speckleRange=32,
        mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY,
    )


def compute_depth_cm(rect_l, rect_r, sgbm, calib):
    gray_l = cv2.cvtColor(rect_l, cv2.COLOR_BGR2GRAY)
    gray_r = cv2.cvtColor(rect_r, cv2.COLOR_BGR2GRAY)

    disp = sgbm.compute(gray_l, gray_r).astype(np.float32) / 16.0

    baseline_mm = float(np.linalg.norm(calib["T"])) * TRANSLATION_TO_MM_SCALE
    fx = float(calib["K_l"][0, 0])
    fy = float(calib["K_l"][1, 1])

    depth_cm = np.zeros_like(disp, dtype=np.float32)
    valid = disp > 0.5
    # (fx * baseline_mm) -> hasil Z dalam mm, lalu dibagi 10 -> cm
    depth_cm[valid] = ((fx * baseline_mm) / disp[valid]) / 10.0

    return disp, depth_cm, fx, fy


def measure_roi_cm(bbox, depth_cm, fx, fy):
    x1, y1, x2, y2 = bbox
    h_img, w_img = depth_cm.shape[:2]
    x1, x2 = max(0, x1), min(w_img, x2)
    y1, y2 = max(0, y1), min(h_img, y2)

    roi_z = depth_cm[y1:y2, x1:x2]
    valid_z = roi_z[roi_z > 0]
    if valid_z.size == 0:
        return None

    z_cm = float(np.median(valid_z))
    w_px = float(max(0, x2 - x1))
    h_px = float(max(0, y2 - y1))

    # Konversi ukuran piksel ke cm pada jarak z_cm
    width_cm = (w_px * z_cm) / fx
    height_cm = (h_px * z_cm) / fy

    return {
        "z_cm": z_cm,
        "width_cm": width_cm,
        "height_cm": height_cm,
        "w_px": w_px,
        "h_px": h_px,
    }


def main():
    calib = load_calibration(CALIB_DIR)
    sgbm = create_sgbm()

    if SOURCE_MODE == "video":
        if not os.path.exists(VIDEO_PATH):
            raise FileNotFoundError(f"Video tidak ditemukan: {VIDEO_PATH}")
        cap = cv2.VideoCapture(VIDEO_PATH)
    elif SOURCE_MODE == "camera":
        cap = cv2.VideoCapture(CAM_INDEX)
    else:
        raise ValueError("SOURCE_MODE harus 'video' atau 'camera'.")

    if not cap.isOpened():
        raise RuntimeError("Sumber stereo tidak bisa dibuka.")

    win_name = "Stereo Measurement"
    cv2.namedWindow(win_name)
    cv2.setMouseCallback(win_name, mouse_callback)

    paused = False
    current_frame = None

    print("Kontrol:")
    print("- Drag mouse pada frame kiri untuk memilih area SUBJEK atau OBJEK")
    print("- Tekan '1' = label SUBJEK | Tekan '2' = label OBJEK")
    print("- Tekan 'p' = pause/resume video | Tekan 'r' = reset ROI | Tekan 'q' = keluar")

    while True:
        if not paused or current_frame is None:
            ret, frame = cap.read()
            if not ret or frame is None:
                break
            current_frame = frame

        frame_l, frame_r = split_stereo_frame(current_frame, SPLIT_MODE)
        rect_l = cv2.remap(frame_l, calib["map_l_x"], calib["map_l_y"], cv2.INTER_LINEAR)
        rect_r = cv2.remap(frame_r, calib["map_r_x"], calib["map_r_y"], cv2.INTER_LINEAR)

        disp, depth_cm, fx, fy = compute_depth_cm(rect_l, rect_r, sgbm, calib)

        vis = rect_l.copy()
        info_lines = [
            f"Mode Label: {roi_state['target_name']} | [1]:SUBJEK [2]:OBJEK [p]:Pause [r]:Reset [q]:Quit"
        ]

        # Gambar kotak yang sedang ditarik atau sudah selesai dipilih
        active_box = None
        if roi_state["drawing"] and roi_state["start"] and roi_state["end"]:
            x1, y1 = roi_state["start"]
            x2, y2 = roi_state["end"]
            active_box = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        elif roi_state["bbox"] is not None:
            active_box = roi_state["bbox"]

        if active_box is not None:
            x1, y1, x2, y2 = active_box
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 255, 0), 2)
            res = measure_roi_cm(active_box, depth_cm, fx, fy)
            if res is not None:
                info_lines.append(
                    f"{roi_state['target_name']} -> Z: {res['z_cm']:.1f} cm | "
                    f"L/P: {res['width_cm']:.1f} cm | T: {res['height_cm']:.1f} cm"
                )
            else:
                info_lines.append(f"{roi_state['target_name']} -> Disparity/Depth tidak valid di ROI ini.")

        for idx, line in enumerate(info_lines):
            cv2.putText(
                vis,
                line,
                (20, 30 + idx * 28),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
            )

        # Visualisasi disparity map
        disp_norm = cv2.normalize(disp, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        disp_color = cv2.applyColorMap(disp_norm, cv2.COLORMAP_JET)

        s = roi_state["scale_disp"]
        cv2.imshow(win_name, cv2.resize(vis, (0, 0), fx=s, fy=s))
        cv2.imshow("Disparity Map", cv2.resize(disp_color, (0, 0), fx=s, fy=s))

        key = cv2.waitKey(1 if SOURCE_MODE == "camera" else 25) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("p"):
            paused = not paused
        elif key == ord("1"):
            roi_state["target_name"] = "SUBJEK"
        elif key == ord("2"):
            roi_state["target_name"] = "OBJEK"
        elif key == ord("r"):
            roi_state["bbox"] = None
            roi_state["start"] = None
            roi_state["end"] = None

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()