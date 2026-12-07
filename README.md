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

## Ringkasan Perhitungan & Evaluasi

### Rumus yang Digunakan
1. **Kedalaman / Jarak (`Z`)** dari *disparity* (`d`), *focal length* ($f_x$), dan *baseline* ($B = \|T\|$):
   $$Z = \frac{f_x \cdot B}{d}$$
2. **Lebar & Tinggi dalam `cm`** pada jarak $Z$ menggunakan lebar piksel ($\Delta x_{\text{px}}$) dan tinggi piksel ($\Delta y_{\text{px}}$):
   $$L_{\text{cm}} = \frac{\Delta x_{\text{px}} \cdot Z}{f_x}, \qquad T_{\text{cm}} = \frac{\Delta y_{\text{px}} \cdot Z}{f_y}$$
3. **Persentase Error** terhadap ukuran asli:
   $$\text{Error (\%)} = \frac{|\text{Terukur} - \text{Asli}|}{\text{Asli}} \times 100\%$$

### Perbandingan Hasil Program vs Ukuran Asli
* **Subjek:** tinggi badan asli sekitar **165–167 cm** (diambil acuan tengah **166.0 cm**).
* **Objek (MSI Bravo 15 B7ED):** ukuran bodi spesifikasi fisik **35.9 cm × 25.9 cm**.

| Target | Parameter | Jarak $Z$ | Hasil Program | Ukuran Asli | Selisih | Error (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **SUBJEK** | Tinggi (`T_box`) | 499.5 cm | 166.6 cm | ~166.0 cm *(165–167 cm)* | +0.6 cm | ~0.36% |
| **SUBJEK** | Lebar (`L`) | 499.5 cm | 54.5 cm | *(opsional)* | — | — |
| **OBJEK (MSI Bravo 15)** | Lebar (`L`) | 473.4 cm | 27.0 cm | 25.9 cm | +1.1 cm | ~4.25% |
| **OBJEK (MSI Bravo 15)** | Tinggi (`T_box`) | 473.4 cm | 39.1 cm | 35.9 cm | +3.2 cm | ~8.91% |

## Video demonstrasi, sebelum dan sesudah hasil eksekusi program
* **Video Input Stereo:**
  * [![video](PCVStereocamproj/Hasil/Thumbnail.png)](https://youtu.be/Q0HFbRJx-QY)
* **Video Demo Program:**
  * [![video](PCVStereocamproj/Hasil/subyek.png)](https://youtu.be/V_D3MX4woCE?t=55)
