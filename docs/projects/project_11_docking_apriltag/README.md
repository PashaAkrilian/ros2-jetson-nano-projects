# Proyek #11 — Docking / AprilTag Alignment

- **Level**: Level 2 - Menengah (Visual Servoing)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_docking`](../../../src/diffbot_docking)
- **Executable / Launch**: `docking`
- **Versi PDF**: [project_11_docking_apriltag.pdf](../../pdf/project_11_docking_apriltag.pdf)

> **Catatan Status**: 4 bug runtime kritis di docking_node.py (terget_topic, create_subsciption, math.atn2, self.kp.angular) telah diperbaiki. Lolos py_compile, colcon build, dan smoke-test PoseStamped -> /cmd_vel di Jetson Nano.

---

## 1. Tujuan Proyek

Kontroler docking presisi dua tahap: fase approach (mendekati target AprilTag hingga jarak target_dist sambil mengarahkan heading) dan fase fine-alignment (koreksi sudut di tempat hingga |angle_err| <= 0.08 rad).

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan docking_node di Jetson Nano untuk menghitung perintah pendekatan dan alignment terhadap pose tag (/tag_pose). |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo + detektor AprilTag (apriltag_ros) yang mempublikasikan pose relatif tag pada /tag_pose (dalam frame base_link). |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `docking_node (diffbot_docking.docking_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Kecepatan approach/alignment menuju dock |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/tag_pose` | `geometry_msgs/msg/PoseStamped` | Reliable (depth=10) | Pose target AprilTag relatif terhadap robot (x depan, y samping) |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Kontrol closed-loop langsung dari pose target |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `target_topic` | `string` | `'/tag_pose'` | Nama topik PoseStamped target docking |
| `target_dist` | `double` | `0.35` | Jarak berhenti akhir dari dock/tag (meter) |
| `kp_linear` | `double` | `0.7` | Gain proporsional jarak linear |
| `kp_angular` | `double` | `1.4` | Gain proporsional koreksi sudut yaw |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Membutuhkan pose target sudah ditransformasi ke frame base_link (x positif maju, y positif kiri).`
- **Catatan QoS**: Default Reliable depth=10. Pastikan detektor tag melakukan transformasi TF camera_link -> base_link sebelum mempublikasikan /tag_pose.

### Graf ROS 2 (ASCII)
```text
[Docker PC: Gazebo + AprilTag Detector] --(/tag_pose)--> [Jetson: docking_node]
[Jetson: docking_node] --(/cmd_vel)-------------------> [Docker PC: DiffBot Base]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_docking
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan docking node:
ros2 run diffbot_docking docking --ros-args -p target_dist:=0.35
# Uji cepat dengan pose dummy di terminal terpisah:
ros2 topic pub --once /tag_pose geometry_msgs/msg/PoseStamped "{header: {frame_id: 'base_link'}, pose: {position: {x: 1.0, y: 0.2}}}"
```

### Contoh Output yang Diharapkan
```text
Pada x=1.0, y=0.2 (dist=1.02m > 0.35m): linear.x=0.25 (terklamp), angular.z~0.28 rad/s.
Ketika dist <= 0.35m dan |angle_err| <= 0.08 rad: linear.x=0.0, angular.z=0.0 (docking selesai).
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika robot menjauh atau berputar liar, pastikan koordinat /tag_pose sudah dalam konvensi REP-103 base_link (bukan frame optik kamera Z-depan).
- Tambahkan timeout di sistem produksi bila tag hilang dari pandangan kamera agar robot berhenti aman.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki typo 'terget_topic' -> 'target_topic', 'create_subsciption' -> 'create_subscription'.
- Memperbaiki typo 'math.atn2' -> 'math.atan2' dan 'self.kp.angular' -> 'self.kp_angular'.
- Membersihkan dependensi sensor_msgs tidak terpakai pada package.xml.

---

## 7. Catatan Sim-to-Real

Untuk docking pengisian daya (charging dock) fisik, perlu ditambahkan kontrol orientasi normal permukaan tag (bukan hanya posisi x,y) serta kalibrasi intrinsik kamera agar estimasi jarak akurat.
