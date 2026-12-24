# Proyek #20 — Sim-to-Real Pipeline Readiness (Domain Randomization + Rosbag Replay)

- **Level**: Level 3 - Lanjut (Validasi & Integrasi)
- **Status Implementasi**: `STUB/MONITOR`
- **Paket ROS 2**: [`diffbot_sim2real_readiness`](../../../src/diffbot_sim2real_readiness)
- **Executable / Launch**: `readiness_checker`
- **Versi PDF**: [project_20_sim2real_readiness.pdf](../../pdf/project_20_sim2real_readiness.pdf)

> **Catatan Status**: Dead code block di readiness_checker_node.py telah dibersihkan dan <depend>geometry_msgs</depend> ditambahkan ke package.xml. Lolos build, py_compile, dan smoke-test status CHECK_STREAM/READY_FOR_BAG_AUDIT di Jetson Nano; domain randomization Gazebo & replay rosbag penuh dijalankan di Docker PC.

---

## 1. Tujuan Proyek

Auditor kesiapan pipeline sim-to-real (readiness_checker) yang memantau kesegaran (freshness) aliran topik kritis (/scan, /cmd_vel, /arm/target_pose) terhadap batas stale_timeout_sec, lalu menerbitkan verdict READY_FOR_BAG_AUDIT atau CHECK_STREAM pada /sim2real/readiness_report.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan readiness_checker di Jetson Nano sebagai gatekeeper pre-flight audit sebelum perekaman rosbag2 atau uji robot fisik. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan simulasi dengan domain randomization (friksi lantai, noise LiDAR/IMU, pencahayaan) serta ros2 bag record / ros2 bag play untuk regresi pipeline. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `readiness_checker_node (diffbot_sim2real_readiness.readiness_checker_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/sim2real/readiness_report` | `std_msgs/msg/String` | Reliable (depth=10) | Verdict berkala 0.33 Hz: READY_FOR_BAG_AUDIT atau CHECK_STREAM + umur pesan |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | SensorDataQoS (BestEffort) | Audit aliran sensor LiDAR |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Audit aliran aktuasi gerak |
| `/arm/target_pose` | `geometry_msgs/msg/PoseStamped` | Reliable (depth=10) | Audit aliran target manipulasi |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Audit streaming pasif kompatibel ROS 2 Foxy (mapping tipe eksplisit) |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `topics` | `string_array` | `['/scan', '/cmd_vel', '/arm/target_pose']` | Daftar topik wajib yang diaudit kesegarannya |
| `stale_timeout_sec` | `double` | `5.0` | Batas umur pesan maksimum sebelum topik dianggap STALE (detik) |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Memverifikasi kontrak lintas subsistem (sensor, base, arm); audit TF dapat dilengkapi via tf2_monitor.`
- **Catatan QoS**: ROS 2 Foxy belum memiliki GenericSubscription Python seperti Humble; node ini secara sengaja memetakan tipe pesan eksplisit dengan SensorDataQoS khusus untuk /scan dan Reliable depth=10 untuk topik lainnya.

### Graf ROS 2 (ASCII)
```text
[Sim/Bag Replay: /scan, /cmd_vel, /arm/target_pose] --> [Jetson: readiness_checker_node]
[Jetson: readiness_checker_node] --(/sim2real/readiness_report)--> [Pre-Flight Audit / CI]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_sim2real_readiness
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Terminal 1: Jalankan readiness checker di Jetson Nano:
ros2 run diffbot_sim2real_readiness readiness_checker --ros-args -p stale_timeout_sec:=5.0
# Terminal 2: Rekam rosbag2 untuk audit sim-to-real:
ros2 bag record /scan /cmd_vel /arm/target_pose /sim2real/readiness_report -o /tmp/sim2real_audit_bag
# Replay rosbag2 (di Docker PC atau Jetson Nano):
ros2 bag play /tmp/sim2real_audit_bag
```

### Contoh Output yang Diharapkan
```text
Saat belum semua stream aktif:
[INFO] [readiness_checker_node]: CHECK_STREAM | /scan=STALE | /cmd_vel=STALE | /arm/target_pose=STALE
Saat semua stream segar (< 5.0s):
[INFO] [readiness_checker_node]: READY_FOR_BAG_AUDIT | /scan=OK(0.2s,n=15) | /cmd_vel=OK(0.1s,n=30) | /arm/target_pose=OK(1.0s,n=2)
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika /scan tetap STALE saat ros2 bag play, pastikan QoS override atau publisher bag kompatibel (SensorDataQoS pada subscriber ini kompatibel dengan Reliable & BestEffort).
- Saat menambahkan topik baru ke parameter 'topics', pastikan tipe pesannya juga terdaftar di type_map bila bukan std_msgs/String.

---

## 6. Hasil Audit & Perbaikan Kode

- Menghapus dead block 'if False else None' dan memindahkan import pesan ke bagian atas file.
- Menambahkan <depend>geometry_msgs</depend> yang sebelumnya hilang di package.xml.

---

## 7. Catatan Sim-to-Real

Validasi sim-to-real membutuhkan: (1) kesamaan kontrak topik, frame TF, dan QoS antara sim dan hardware, (2) pengujian domain randomization di Docker PC, dan (3) regresi deterministic rosbag2 replay sebelum menyalakan motor pada robot fisik.
