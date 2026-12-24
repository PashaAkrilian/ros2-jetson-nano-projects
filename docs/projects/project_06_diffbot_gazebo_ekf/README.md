# Proyek #06 — Differential Drive Robot di Gazebo (URDF/Xacro, Odom, IMU, EKF)

- **Level**: Level 2 - Menengah (Simulasi & Sensor)
- **Status Implementasi**: `STUB/MONITOR`
- **Paket ROS 2**: [`diffbot_description`](../../../src/diffbot_description), [`diffbot_odom_eval`](../../../src/diffbot_odom_eval)
- **Executable / Launch**: `odom_ekf_compare`
- **Versi PDF**: [project_06_diffbot_gazebo_ekf.pdf](../../pdf/project_06_diffbot_gazebo_ekf.pdf)

> **Catatan Status**: URDF/Xacro diffbot.urdf.xacro (dipasang via CMakeLists.txt) dan node evaluasi odom_ekf_compare telah diperbaiki dan lolos build/py_compile di Jetson Nano. Simulasi Gazebo, xacro expansion, dan robot_localization EKF di-offload ke Docker PC (root@dimas).

---

## 1. Tujuan Proyek

Model robot differential-drive (diffbot) berbasis URDF/Xacro dengan roda kiri/kanan dan frame IMU, dipasangkan dengan node evaluator edge (odom_ekf_compare) untuk mengukur divergensi Euclidean antara wheel odometry mentah (/odom) dan estimasi EKF (/odometry/filtered).

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menyimpan deskripsi URDF/Xacro dan menjalankan node monitor ringan odom_ekf_compare untuk memantau selisih drift raw odom vs EKF secara real-time. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo Classic, memproses xacro -> URDF, robot_state_publisher, plugin diff_drive + IMU, serta node ekf_node (robot_localization) yang menerbitkan /odometry/filtered. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `odom_ekf_compare (diffbot_odom_eval.odom_ekf_compare:main) [Jetson Nano]`
- `gazebo / robot_state_publisher / ekf_filter_node [Docker PC offload]`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `(log stdout)` | `ROS 2 Logger INFO` | - | Laporan periodik 1 Hz: raw=(x,y) ekf=(x,y) diff=d.dddm |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/odom` | `nav_msgs/msg/Odometry` | Reliable (depth=10) | Wheel odometry mentah dari Gazebo diff_drive |
| `/odometry/filtered` | `nav_msgs/msg/Odometry` | Reliable (depth=10) | Odometry terfusi IMU+wheel dari EKF robot_localization |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Monitoring pasif; tidak memanggil service |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `URDF properties` | `xacro` | `wheel_radius=0.065m, wheel_sep=0.28m` | Geometri dasar diffbot pada diffbot.urdf.xacro |

### TF2 Frame & Catatan QoS
- **TF Frames**: `odom -> base_link -> {left_wheel_link, right_wheel_link, imu_link}`
- **Catatan QoS**: Reliable depth=10 pada /odom dan /odometry/filtered. Pastikan use_sim_time konsisten bila membandingkan timestamp dengan rosbag.

### Graf ROS 2 (ASCII)
```text
[Docker PC: Gazebo DiffBot + EKF]
  |--(/odom)--------------> [Jetson: odom_ekf_compare]
  |--(/odometry/filtered)-> [Jetson: odom_ekf_compare] --> Log drift (m)
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_description diffbot_odom_eval
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# [Docker PC root@dimas] Jalankan Gazebo + DiffBot + robot_localization EKF
# [Jetson Nano] Jalankan evaluator perbandingan odom vs EKF:
ros2 run diffbot_odom_eval odom_ekf_compare
# Verifikasi file URDF terinstal di install/share:
ls -la $(ros2 pkg prefix diffbot_description)/share/diffbot_description/urdf/
```

### Contoh Output yang Diharapkan
```text
[INFO] [odom_ekf_compare]: raw=(1.24,0.08) ekf=(1.21,0.05) diff=0.042m
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Paket xacro tidak terinstal di Jetson Nano (terkonfirmasi saat audit); proses konversi xacro ke URDF dilakukan di Docker PC.
- Jika odom_ekf_compare diam tidak mencetak log, periksa apakah /odom DAN /odometry/filtered sama-sama aktif dengan 'ros2 topic list'.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki 3 bug di odom_ekf_compare.py: SyntaxError kurang tanda kurung tutup, NameError 'odometry' -> 'Odometry', dan AttributeError 'self.ekf_odomx' -> 'self.ekf_odom.x', serta menormalkan topik '/odometry/filtered'.
- Menambahkan install(DIRECTORY urdf ...) pada diffbot_description/CMakeLists.txt agar URDF ikut terinstal.

---

## 7. Catatan Sim-to-Real

URDF saat ini belum menyertakan tag <inertial> dan plugin Gazebo <gazebo> secara eksplisit; di Docker PC/hardware pastikan matriks inersia, kovariansi IMU, dan kalibrasi radius/jarak roda disetel akurat agar EKF tidak mengalami divergensi.
