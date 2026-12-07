import os
import cv2
import numpy as np

# ==========================================
# KONFIGURASI
# ==========================================
CALIB_DIR = "Calibrationdata"
PATTERN_SIZE = (10, 7)      # Inner corners (kolom, baris)
SQUARE_SIZE_MM = 25.0     # Ukuran 1 kotak dalam mm

SOURCE_MODE = "camera"    # "camera" atau "video"
CAM_INDEX = 0             # Indeks kamera stereo jika SOURCE_MODE = "camera"
VIDEO_PATH = "videos/rekaman_stereo.mp4"
SPLIT_MODE = "horizontal" # "horizontal" (kiri-kanan) atau "vertical" (atas-bawah)
LINE_STEP = 40            # Jarak antar garis epipolar horizontal (piksel)


def load_rectify_maps(calib_dir):
    map_l_x = np.load(os.path.join(calib_dir, "map_l_x.npy"))
    map_l_y = np.load(os.path.join(calib_dir, "map_l_y.npy"))
    map_r_x = np.load(os.path.join(calib_dir, "map_r_x.npy"))
    map_r_y = np.load(os.path.join(calib_dir, "map_r_y.npy"))
    return map_l_x, map_l_y, map_r_x, map_r_y


def split_stereo_frame(frame, mode="horizontal"):
    h, w = frame.shape[:2]
    if mode == "horizontal":
        return frame[:, : w // 2], frame[:, w // 2 :]
    if mode == "vertical":
        return frame[: h // 2, :], frame[h // 2 :, :]
    raise ValueError("SPLIT_MODE harus 'horizontal' atau 'vertical'.")


def draw_epipolar_grid(rect_l, rect_r, step=40):
    combined = np.hstack((rect_l, rect_r))
    h, w = combined.shape[:2]
    for y in range(step, h, step):
        cv2.line(combined, (0, y), (w, y), (0, 255, 0), 1)
    # Garis pemisah tengah antara frame kiri dan kanan
    cv2.line(combined, (w // 2, 0), (w // 2, h), (0, 255, 255), 2)
    return combined


def check_chessboard(gray):
    flags = (
        cv2.CALIB_CB_ADAPTIVE_THRESH
        + cv2.CALIB_CB_NORMALIZE_IMAGE
        + cv2.CALIB_CB_FAST_CHECK
    )
    found, corners = cv2.findChessboardCorners(gray, PATTERN_SIZE, flags)
    if found:
        criteria = (
            cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
            30,
            0.001,
        )
        corners = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
    return found, corners


def main():
    map_l_x, map_l_y, map_r_x, map_r_y = load_rectify_maps(CALIB_DIR)

    if SOURCE_MODE == "camera":
        cap = cv2.VideoCapture(CAM_INDEX)
    elif SOURCE_MODE == "video":
        if not os.path.exists(VIDEO_PATH):
            raise FileNotFoundError(f"Video tidak ditemukan: {VIDEO_PATH}")
        cap = cv2.VideoCapture(VIDEO_PATH)
    else:
        raise ValueError("SOURCE_MODE harus 'camera' atau 'video'.")

    if not cap.isOpened():
        raise RuntimeError("Sumber stereo tidak bisa dibuka.")

    print("Klik jendela 'Rectify Test' lalu tekan 'c' untuk simpan screenshot, 'q' untuk keluar.")
    snap_idx = 1

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            break

        frame_l, frame_r = split_stereo_frame(frame, SPLIT_MODE)

        rect_l = cv2.remap(frame_l, map_l_x, map_l_y, cv2.INTER_LINEAR)
        rect_r = cv2.remap(frame_r, map_r_x, map_r_y, cv2.INTER_LINEAR)

        # Cek deteksi pola chessboard 10x7 (25mm) pada frame kiri hasil rektifikasi
        gray_l = cv2.cvtColor(rect_l, cv2.COLOR_BGR2GRAY)
        found, corners = check_chessboard(gray_l)
        if found:
            cv2.drawChessboardCorners(rect_l, PATTERN_SIZE, corners, found)

        vis = draw_epipolar_grid(rect_l, rect_r, step=LINE_STEP)
        status_text = f"Board 10x7 (25mm): {'DETECTED' if found else 'NO'} | [c]: Capture | [q]: Quit"
        cv2.putText(vis, status_text, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 0), 2)

        preview = cv2.resize(vis, (0, 0), fx=0.5, fy=0.5)
        cv2.imshow("Rectify Test", preview)

        key = cv2.waitKey(1 if SOURCE_MODE == "camera" else 25) & 0xFF
        if key == ord("c"):
            cv2.imwrite(f"rectify_check_{snap_idx:02d}.png", vis)
            print(f"[TERSIMPAN] rectify_check_{snap_idx:02d}.png")
            snap_idx += 1
        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()