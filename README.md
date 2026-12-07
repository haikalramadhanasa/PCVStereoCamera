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
├── rectify-test.py
├── measure-stereo.py
└── README.md
```
## Video demonstrasi, sebelum dan sesudah hasil eksekusi program
* **Video Input Stereo:**
  * [![video](PCVStereocamproj/Hasil/Thumbnail.png)](https://youtu.be/Q0HFbRJx-QY)
* **Video Demo Program:**
  * [![video](PCVStereocamproj/Hasil/subyek.png)](https://youtu.be/V_D3MX4woCE?t=55)
