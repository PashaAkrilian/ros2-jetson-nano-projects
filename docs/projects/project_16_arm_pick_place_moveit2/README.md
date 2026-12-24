# Proyek #16 — 6-DOF Robot Arm Pick-and-Place (MoveIt 2)

- **Level**: Level 3 - Lanjut (Manipulasi & MoveIt 2)
- **Status Implementasi**: `STUB/MONITOR`
- **Paket ROS 2**: [`diffbot_arm_pick_place`](../../../src/diffbot_arm_pick_place)
- **Executable / Launch**: `pick_place_client`
- **Versi PDF**: [project_16_arm_pick_place_moveit2.pdf](../../pdf/project_16_arm_pick_place_moveit2.pdf)

> **Catatan Status**: Typo nama node 'pick_place_clint_node' dan format log telah diperbaiki. Lolos build, py_compile, dan smoke-test penerbitan /arm/target_pose & /arm/task_state di Jetson Nano. MoveIt 2 move_group dan simulasi lengan 6-DOF dijalankan offload di Docker PC (root@dimas).

---

## 1. Tujuan Proyek

Node client sekuens pick-and-place 6 tahap (APPROACH_PICK -> PICK -> LIFT -> APPROACH_PLACE -> PLACE -> RETREAT) yang menerbitkan pose target end-effector (/arm/target_pose) dan state tugas (/arm/task_state) setiap 3 detik untuk dieksekusi oleh MoveIt 2 di Docker PC.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan pick_place_client ringan di Jetson Nano sebagai orchestrator urutan target pose dan status tugas manipulasi. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan MoveIt 2 (move_group, OMPL planner, IK solver, collision checking) serta simulasi Gazebo/RViz lengan 6-DOF yang mengonsumsi /arm/target_pose. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `pick_place_client_node (diffbot_arm_pick_place.pick_place_client_node:main) [Jetson Nano]`
- `move_group / arm_executor_bridge [Docker PC offload]`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/arm/target_pose` | `geometry_msgs/msg/PoseStamped` | Reliable (depth=10) | Target pose end-effector (x,y,z) dalam frame base_link tiap 3 detik |
| `/arm/task_state` | `std_msgs/msg/String` | Reliable (depth=10) | Label tahap aktif (APPROACH_PICK..RETREAT) |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| *(tidak ada topik subscribe)* | - | - | - |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `PC Offload: /move_action` | `moveit_msgs/action/MoveGroup` | Eksekusi motion planning 6-DOF dilakukan oleh bridge/MoveIt 2 di Docker PC |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `tasks (internal)` | `6 tahap` | `Pick (0.35,0,0.15) -> Place (0,0.35,0.15)` | Urutan 6 pose target end-effector |

### TF2 Frame & Catatan QoS
- **TF Frames**: `base_link -> link_1..link_6 -> tool0 / ee_link (referensi pose: base_link)`
- **Catatan QoS**: Reliable depth=10 agar tidak ada transisi tahap pick/place yang terlewat oleh bridge MoveIt 2 di Docker PC.

### Graf ROS 2 (ASCII)
```text
[Jetson: pick_place_client_node]
  |--(/arm/target_pose: PoseStamped)--> [Docker PC: MoveIt 2 Bridge / move_group]
  |--(/arm/task_state: String)--------> [Docker PC: Gripper / State Monitor]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_arm_pick_place
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan pick-and-place task publisher di Jetson Nano:
ros2 run diffbot_arm_pick_place pick_place_client
# Verifikasi output topik di terminal lain:
ros2 topic echo /arm/task_state
ros2 topic echo /arm/target_pose --once
```

### Contoh Output yang Diharapkan
```text
[INFO] [pick_place_client_node]: Task [1/6] APPROACH_PICK: (0.35, 0.0, 0.35)
[INFO] [pick_place_client_node]: Task [2/6] PICK: (0.35, 0.0, 0.15)
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Paket moveit_msgs tidak terinstal di Jetson Nano (terkonfirmasi saat audit); oleh karena itu node edge memakai antarmuka PoseStamped + String yang netral dan ringan.
- Pastikan pose target berada dalam workspace kinematik lengan 6-DOF yang digunakan di Docker PC agar IK tidak gagal.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki typo nama node 'pick_place_clint_node' -> 'pick_place_client_node' dan menutup kurung pada string log.
- Melengkapi metadata description & license di package.xml dan setup.py.

---

## 7. Catatan Sim-to-Real

Pada lengan robot fisik, timer terbuka 3 detik harus diganti dengan sinkronisasi Action feedback (menunggu trajektori selesai dan konfirmasi gripper tertutup) serta deteksi objek berbasis kamera.
