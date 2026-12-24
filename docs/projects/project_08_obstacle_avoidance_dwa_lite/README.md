# Proyek #08 — Obstacle Avoidance (VFH / DWA-lite)

- **Level**: Level 2 - Menengah (Navigasi Reaktif)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_obstacle_avoidance`](../../../src/diffbot_obstacle_avoidance)
- **Executable / Launch**: `dwa_lite_avoidance`
- **Versi PDF**: [project_08_obstacle_avoidance_dwa_lite.pdf](../../pdf/project_08_obstacle_avoidance_dwa_lite.pdf)

> **Catatan Status**: 9 bug sintaks dan logika pada dwa_lite_avoidance.py telah diperbaiki sepenuhnya. Lolos py_compile, colcon build, dan smoke-test pemrosesan LaserScan -> /cmd_vel di Jetson Nano.

---

## 1. Tujuan Proyek

Algoritma penghindaran rintangan reaktif DWA-lite yang mengevaluasi N kandidat kecepatan sudut (w dalam [-1.2, +1.2] rad/s) berdasarkan fungsi skor clearance sektor, penalti perubahan heading, dan penalti tabrakan keras di bawah safe_dist.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan dwa_lite_avoidance secara real-time di Jetson Nano untuk memilih trajektori sudut optimal tanpa membebani RAM. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan lingkungan simulasi Gazebo dengan rintangan statis/acak serta menyuplai /scan. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `dwa_lite_avoidance (diffbot_obstacle_avoidance.dwa_lite_avoidance:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Kandidat kecepatan terbaik (linear.x & angular.z) |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | SensorDataQoS (BestEffort) | Data LiDAR 2D untuk evaluasi clearance multi-sektor |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Evaluasi reaktif tiap callback LaserScan |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `desired_speed` | `double` | `0.28` | Kecepatan linear nominal saat ruang depan >= safe_dist (m/s) |
| `safe_dist` | `double` | `0.65` | Jarak aman minimum sebelum penalti tabrakan -10.0 aktif (m) |
| `num_candidates` | `integer` | `15` | Jumlah kandidat kecepatan sudut w yang disampel |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Mengasumsikan frame LaserScan sejajar sumbu maju base_link.`
- **Catatan QoS**: Subscribing /scan memakai qos_profile_sensor_data (BestEffort); publishing /cmd_vel memakai Reliable depth=10.

### Graf ROS 2 (ASCII)
```text
[Docker PC Gazebo / LiDAR] --(/scan, SensorDataQoS)--> [Jetson: dwa_lite_avoidance]
[Jetson: dwa_lite_avoidance] --(/cmd_vel, Reliable)--> [Docker PC Gazebo / Base]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_obstacle_avoidance
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan penghindaran rintangan DWA-lite:
ros2 run diffbot_obstacle_avoidance dwa_lite_avoidance --ros-args -p safe_dist:=0.65 -p num_candidates:=15
# Pantau perintah kecepatan terpilih:
ros2 topic echo /cmd_vel
```

### Contoh Output yang Diharapkan
```text
Saat depan bebas (>= 0.65 m), linear.x=0.28 m/s dan angular.z mengarah ke celah dengan clearance terbesar dan penalti belok terkecil; saat terhalang (< 0.65 m), linear.x melambat ke 0.06 m/s.
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika robot terus berputar di tempat pada ruang sempit, turunkan safe_dist (misal 0.45 m) atau naikkan num_candidates menjadi 21.
- Pastikan tidak ada node lain (seperti wall_follower atau teleop) yang bersamaan menulis ke /cmd_vel.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki IndentationError di loop kandidat, SyntaxError 'def main(args=None)' tanpa titik dua, dan typo 'front_min -' -> 'front_min ='.
- Memperbaiki safe_dist membaca integer_value -> double_value, typo LaserSacn/LasserScan/scan_sc/vlas/pubish.
- Memperbaiki pembuatan self.pub (sebelumnya salah menimpa self.sub dengan create_subscription Twist) dan menerapkan qos_profile_sensor_data.

---

## 7. Catatan Sim-to-Real

DWA-lite tidak mempertimbangkan dinamika akselerasi dan footprint persegi panjang robot secara penuh; untuk deployment nyata tambahkan inflation radius sebesar setengah lebar robot + margin pengereman.
