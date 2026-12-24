# Proyek #01 — TurtleSim Square & Circle Controller

- **Level**: Level 1 - Dasar (Core ROS 2)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`turtle_square_circle`](../../../src/turtle_square_circle)
- **Executable / Launch**: `controller`
- **Versi PDF**: [project_01_turtlesim_square_circle.pdf](../../pdf/project_01_turtlesim_square_circle.pdf)

> **Catatan Status**: Paket lolos py_compile, colcon build --symlink-install, dan smoke-test node di Jetson Nano. File duplikat rusak src/turtle_square_circle/controller.py telah dihapus dan dependensi std_srvs ditambahkan ke package.xml.

---

## 1. Tujuan Proyek

Kontroler gerak otonom berbasis finite-state machine (fase move dan turn) untuk menggambar pola persegi 4 sisi serta mode lingkaran pada simulator ringan TurtleSim, lengkap dengan kontrol warna pena melalui service /turtle1/set_pen.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan node controller (SquareCircleController) dan turtlesim_node secara lokal (beban CPU/RAM sangat ringan, cocok langsung di Jetson Nano 4GB). |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Opsional: dapat menjalankan turtlesim_node GUI di Docker PC (X11/VNC) sementara node controller berjalan di Jetson Nano melalui ROS_DOMAIN_ID=0. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `square_circle_controller (turtle_square_circle.controller:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Perintah kecepatan linear.x & angular.z pada 20 Hz |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/turtle1/pose` | `turtlesim/msg/Pose` | Reliable (depth=10) | Feedback posisi (x, y, theta) kura-kura untuk kontrol loop tertutup |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `Client: /turtle1/set_pen` | `turtlesim/srv/SetPen` | Mengubah warna & ketebalan garis pena saat mulai dan setelah 2 sisi |
| `Client: /clear` | `std_srvs/srv/Empty` | Client siap pakai untuk membersihkan kanvas arena |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `mode` | `string` | `'square'` | Mode lintasan: 'square' (persegi 4 sisi) atau 'circle' (lingkaran kontinu) |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Tidak menggunakan TF2 (koordinat 2D kanvas TurtleSim [0..11] m).`
- **Catatan QoS**: Menggunakan default Reliable depth=10; cocok dengan turtlesim_node bawaan ROS 2 Foxy.

### Graf ROS 2 (ASCII)
```text
[turtlesim_node] --(/turtle1/pose)--> [square_circle_controller]
[square_circle_controller] --(/turtle1/cmd_vel)--> [turtlesim_node]
[square_circle_controller] ==(srv: /turtle1/set_pen, /clear)==> [turtlesim_node]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select turtle_square_circle
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Terminal 1 (Jetson Nano dengan DISPLAY atau Docker PC):
ros2 run turtlesim turtlesim_node
# Terminal 2 (Jetson Nano - mode persegi):
ros2 run turtle_square_circle controller --ros-args -p mode:=square
# Atau mode lingkaran:
ros2 run turtle_square_circle controller --ros-args -p mode:=circle
# Verifikasi topik:
ros2 topic echo /turtle1/cmd_vel --once
```

### Contoh Output yang Diharapkan
```text
Kura-kura bergerak membentuk persegi 2.0 unit x 2.0 unit dengan perubahan warna pena setelah sisi ke-2, lalu log mencetak:
[INFO] [square_circle_controller]: Pola persegi selesai.
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika muncul error Qt/DISPLAY saat menjalankan turtlesim_node via SSH tanpa monitor, jalankan turtlesim_node di Docker PC (dengan X11/VNC) atau aktifkan Xvfb/X11 forwarding pada ROS_DOMAIN_ID=0.
- Jika kura-kura tidak bergerak, pastikan /turtle1/pose terpublikasi dengan 'ros2 topic hz /turtle1/pose'.

---

## 6. Hasil Audit & Perbaikan Kode

- Menghapus file duplikat rusak src/turtle_square_circle/controller.py yang gagal py_compile.
- Menambahkan <depend>std_srvs</depend> dan melengkapi metadata package.xml serta setup.py.

---

## 7. Catatan Sim-to-Real

Pola state-machine move/turn berbasis odometri ini menjadi fondasi gerak open/closed-loop pada robot nyata; di robot fisik diperlukan toleransi slip roda dan akselerasi trapezoidal agar tidak terjadi overshoot sudut 90 derajat.
