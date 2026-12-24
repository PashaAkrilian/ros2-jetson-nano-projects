# Proyek #07 — Wall Follower (Reactive Navigation)

- **Level**: Level 2 - Menengah (Navigasi Reaktif)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_wall_follower`](../../../src/diffbot_wall_follower)
- **Executable / Launch**: `wall_follower`
- **Versi PDF**: [project_07_wall_follower.pdf](../../pdf/project_07_wall_follower.pdf)

> **Catatan Status**: 6 bug kritis di wall_follower_node.py (import LeserScan, typo terget_dist, early return di loop _sector_min, clamping min(-.9), WallfollowerNode, nope.pub) telah diperbaiki dan QoS disesuaikan ke SensorDataQoS. Lolos py_compile, colcon build, dan smoke-test LaserScan -> /cmd_vel di Jetson Nano.

---

## 1. Tujuan Proyek

Kontroler navigasi reaktif pengikut dinding kanan (right-hand wall follower) berbasis data LaserScan 2D: memantau sektor depan (-20..+20 deg) untuk menghindari tabrakan dan sektor kanan (-110..-50 deg) dengan kontrol proporsional untuk menjaga jarak target_dist.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan node wall_follower secara real-time di Jetson Nano (komputasi O(N) sangat ringan pada array LaserScan). |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan simulasi Gazebo dunia koridor/labirin dan mempublikasikan sensor LiDAR /scan serta menerima /cmd_vel. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `wall_follower_node (diffbot_wall_follower.wall_follower_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Perintah kecepatan linear.x & angular.z hasil kontrol reaktif |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | SensorDataQoS (BestEffort) | Data jarak LiDAR 2D dari Gazebo atau LiDAR fisik |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Kontroler reaktif murni tanpa service/action |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `target_dist` | `double` | `0.6` | Jarak ideal terhadap dinding kanan (meter) |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Mengasumsikan LaserScan sejajar orientasi maju base_link (0 deg = depan, -90 deg = kanan).`
- **Catatan QoS**: Subscribing /scan menggunakan qos_profile_sensor_data (BestEffort) agar kompatibel dengan publisher Gazebo ray_sensor (BestEffort) maupun driver LiDAR Reliable.

### Graf ROS 2 (ASCII)
```text
[Docker PC Gazebo / LiDAR] --(/scan, SensorDataQoS)--> [Jetson: wall_follower_node]
[Jetson: wall_follower_node] --(/cmd_vel, Reliable)--> [Docker PC Gazebo / Base]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_wall_follower
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan node wall follower di Jetson Nano:
ros2 run diffbot_wall_follower wall_follower --ros-args -p target_dist:=0.6
# Cek output /cmd_vel saat /scan aktif:
ros2 topic echo /cmd_vel
```

### Contoh Output yang Diharapkan
```text
Jika rintangan depan < 0.55 m: linear.x=0.05, angular.z=0.8 (belok kiri menjauh).
Jika depan aman: linear.x=0.22, angular.z=clamp(1.2 * (target_dist - right), -0.8, 0.8).
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika node tidak menerima /scan dari Gazebo, cek QoS publisher dengan 'ros2 topic info /scan -v' (node ini sudah memakai SensorDataQoS agar kompatibel).
- Jika robot berbelok ke arah berlawanan, periksa konvensi sudut angle_min/angle_max pada driver LiDAR (beberapa LiDAR memakai rentang 0..2pi alih-alih -pi..+pi).

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki import LeserScan -> LaserScan dan typo parameter terget_dist -> target_dist.
- Memperbaiki bug logika kritis: unindent 'return min(vals)' yang sebelumnya keluar pada iterasi pertama loop.
- Memperbaiki clamping angular 'min(-.9, ...)' -> 'min(0.8, ...)', typo kelas WallfollowerNode, typo 'nope.pub', dan mengganti QoS /scan ke qos_profile_sensor_data.

---

## 7. Catatan Sim-to-Real

Pada LiDAR nyata (seperti RPLiDAR A1/A2), noise titik tunggal dapat memicu belokan mendadak; pertimbangkan filter median atau persentil ke-10 pada tiap sektor sebelum masuk kontroler P/PD.
