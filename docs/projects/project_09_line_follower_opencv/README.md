# Proyek #09 — Line Follower (OpenCV + cv_bridge)

- **Level**: Level 2 - Menengah (Computer Vision)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_line_follower`](../../../src/diffbot_line_follower)
- **Executable / Launch**: `line_follower`
- **Versi PDF**: [project_09_line_follower_opencv.pdf](../../pdf/project_09_line_follower_opencv.pdf)

> **Catatan Status**: 4 bug kritis (self.sub menimpa publisher, slice 'o:w', cv2COLOR_BRG2GRAY, typo 'maks') telah diperbaiki dan QoS kamera disesuaikan ke SensorDataQoS. Terverifikasi dengan OpenCV + cv_bridge asli di Jetson Nano.

---

## 1. Tujuan Proyek

Node visi komputer pengikut garis gelap menggunakan OpenCV dan cv_bridge: mengambil Region of Interest (35% bagian bawah citra), konversi grayscale, thresholding biner terbalik, perhitungan centroid momen piksel (cx), dan kontrol proporsional kemudi.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan line_follower secara lokal di Jetson Nano (OpenCV 4 + cv_bridge tersedia natif); beban CPU rendah karena hanya memproses ROI 35% bawah. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo dengan kamera depan/bawah pada lintasan garis dan mempublikasikan /camera/image_raw. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `line_follower_node (diffbot_line_follower.line_follower_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Perintah linear.x & angular.z hasil pelacakan centroid garis |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/camera/image_raw` | `sensor_msgs/msg/Image` | SensorDataQoS (BestEffort) | Citra RGB/BGR dari kamera simulasi atau kamera CSI/USB |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Pipeline visi komputer streaming tanpa service |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `image_topic` | `string` | `'/camera/image_raw'` | Topik citra input kamera |
| `linear_speed` | `double` | `0.18` | Kecepatan maju saat garis terdeteksi (m/s) |
| `kp_steer` | `double` | `0.004` | Gain proporsional error piksel horizontal ke rad/s |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Tidak menggunakan TF2 (kontrol langsung di ruang citra 2D / image-based visual servoing).`
- **Catatan QoS**: Subscribing citra kamera memakai qos_profile_sensor_data agar tidak menumpuk frame lama di jaringan Wi-Fi antara Docker PC dan Jetson Nano.

### Graf ROS 2 (ASCII)
```text
[Docker PC Gazebo / USB Cam] --(/camera/image_raw, SensorDataQoS)--> [Jetson: line_follower_node (OpenCV)]
[Jetson: line_follower_node] --(/cmd_vel, Reliable)-----------------> [Docker PC Gazebo / Base]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_line_follower
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan node line follower:
ros2 run diffbot_line_follower line_follower --ros-args -p image_topic:=/camera/image_raw -p kp_steer:=0.004
# Pantau perintah kemudi:
ros2 topic echo /cmd_vel
```

### Contoh Output yang Diharapkan
```text
Saat garis gelap berada di kiri pusat citra (cx < w/2), angular.z bernilai positif (belok kiri) dengan linear.x=0.18. Jika garis hilang (m00 == 0), robot berhenti maju (linear.x=0.0) dan mencari perlahan (angular.z=0.25).
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Pada Jetson Nano ARM64 (Ubuntu 20.04, ROS 2 Foxy), selalu pastikan 'import cv2' dieksekusi SEBELUM 'from cv_bridge import CvBridge' untuk mencegah error 'SystemError: initialization of cv_bridge_boost' (sudah diterapkan di line_follower_node.py).
- Jika bandwidth citra raw resolusi tinggi membuat delay di Wi-Fi, turunkan resolusi kamera simulasi (misal 320x240 @ 15 FPS) atau gunakan image_transport compressed.
- Jika garis tidak terdeteksi di lingkungan terang, sesuaikan nilai threshold (default 70) atau gunakan adaptive thresholding.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki self.sub = create_publisher -> self.pub = create_publisher.
- Memperbaiki typo 'o:w' -> '0:w', 'cv2COLOR_BRG2GRAY' -> 'cv2.COLOR_BGR2GRAY', dan 'maks' -> 'mask'.
- Menghapus import numpy tidak terpakai dan memakai qos_profile_sensor_data untuk subscriber Image.

---

## 7. Catatan Sim-to-Real

Threshold statis (70) sensitif terhadap bayangan dan pantulan lantai fisik. Untuk sim-to-real disarankan normalisasi pencahayaan (CLAHE / HSV Value channel) atau Otsu thresholding.
