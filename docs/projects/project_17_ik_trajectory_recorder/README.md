# Proyek #17 — Inverse Kinematics & Trajectory Recorder

- **Level**: Level 3 - Lanjut (Manipulasi & Replay)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_arm_trajectory`](../../../src/diffbot_arm_trajectory)
- **Executable / Launch**: `trajectory_recorder`
- **Versi PDF**: [project_17_ik_trajectory_recorder.pdf](../../pdf/project_17_ik_trajectory_recorder.pdf)

> **Catatan Status**: Kode trajectory_recorder_node.py bersih; lolos py_compile, colcon build, dan smoke-test mode record & mode replay JSON end-to-end bersama pick_place_client di Jetson Nano.

---

## 1. Tujuan Proyek

Node dwi-mode (record dan replay) untuk merekam rangkaian pose end-effector dari /arm/target_pose ke file JSON terstruktur serta memutarnya kembali ke /arm/replay_pose disertai status progres /arm/trajectory_status.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan trajectory_recorder secara penuh di Jetson Nano untuk merekam waypoint pose ke JSON dan memutar ulang ke solver IK di Docker PC. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan solver Inverse Kinematics (MoveIt 2 / KDL / Trac-IK) yang berlangganan /arm/replay_pose untuk menggerakkan sendi lengan. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `trajectory_recorder_node (diffbot_arm_trajectory.trajectory_recorder_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/arm/replay_pose` | `geometry_msgs/msg/PoseStamped` | Reliable (depth=10) | Waypoint pose yang diputar ulang setiap 2 detik pada mode replay |
| `/arm/trajectory_status` | `std_msgs/msg/String` | Reliable (depth=10) | Indikator progres REPLAY_i/N |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/arm/target_pose` | `geometry_msgs/msg/PoseStamped` | Reliable (depth=10) | Sumber pose yang direkam saat mode='record' |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Konfigurasi mode & path file melalui ROS 2 parameter |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `mode` | `string` | `'record'` | Mode operasi: 'record' atau 'replay' |
| `file_path` | `string` | `'/tmp/arm_trajectory.json'` | Path file JSON penyimpanan trajektori |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Menyimpan frame_id dari header pesan (default 'base_link').`
- **Catatan QoS**: Reliable depth=10 agar seluruh titik trajektori terekam dan diputar ulang tanpa kehilangan urutan.

### Graf ROS 2 (ASCII)
```text
Mode RECORD:
  [pick_place_client] --(/arm/target_pose)--> [trajectory_recorder] --> (arm_trajectory.json)
Mode REPLAY:
  (arm_trajectory.json) --> [trajectory_recorder] --(/arm/replay_pose)--> [Docker PC IK Solver]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_arm_trajectory
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Langkah 1 (Record): Jalankan pick_place_client & recorder bersamaan:
ros2 run diffbot_arm_trajectory trajectory_recorder --ros-args -p mode:=record -p file_path:=/tmp/arm_trajectory.json
# Langkah 2 (Replay): Putar ulang trajektori tersimpan:
ros2 run diffbot_arm_trajectory trajectory_recorder --ros-args -p mode:=replay -p file_path:=/tmp/arm_trajectory.json
# Pantau hasil replay:
ros2 topic echo /arm/trajectory_status
```

### Contoh Output yang Diharapkan
```text
Mode record: [INFO] [trajectory_recorder_node]: Terekam #1: (0.35, 0.00, 0.35)
Mode replay: [INFO] [trajectory_recorder_node]: Replay REPLAY_1/6: (0.35, 0.00, 0.35)
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika mode replay tidak menerbitkan pesan, periksa keberadaan dan isi file JSON ('cat /tmp/arm_trajectory.json').
- Catatan: /tmp akan terhapus setelah reboot; simpan ke direktori workspace/data untuk perekaman permanen.

---

## 6. Hasil Audit & Perbaikan Kode

- Memverifikasi kode bebas bug sintaks/runtime serta melengkapi metadata package.xml dan setup.py.

---

## 7. Catatan Sim-to-Real

Versi produksi sebaiknya juga merekam orientasi quaternion lengkap (qx, qy, qz, qw) dan sudut sendi (JointState) agar replay deterministik dan terhindar dari ambiguitas solusi IK multi-cabang.
