# Pengukuran Jarak dan Dimensi Subjek & Objek Menggunakan Stereo Vision

## Ringkasan Proyek
Proyek ini mengimplementasikan pipeline *stereo vision* menggunakan Python (`OpenCV` dan `NumPy`) berdasarkan data kalibrasi kamera stereo (`10x7` *inner corners*, ukuran kotak `25 mm`) untuk melakukan rektifikasi citra, estimasi *disparity* dan kedalaman (`Z`), serta pengukuran dimensi subjek dan objek dalam satuan `cm`.

## Struktur Repositori
```text
.
├── Calibrationdata/
│   ├── K_l.npy, K_r.npy
│   ├── dist_l.npy, dist_r.npy
│   ├── R.npy, T.npy, Q.npy
│   ├── roi_l.npy, roi_r.npy, img_size.npy
│   └── map_l_x.npy, map_l_y.npy, map_r_x.npy, map_r_y.npy
├── videos/
│   └── videotest.mp4
├── demo/
│   └── stereo_demo.mp4
├── rectify-test.py
├── measure-stereo.py
└── README.md
