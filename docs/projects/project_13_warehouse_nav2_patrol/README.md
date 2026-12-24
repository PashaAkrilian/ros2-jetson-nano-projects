# Proyek #13 — Autonomous Warehouse Navigation (Nav2)

- **Level**: Level 3 - Lanjut (Nav2 Autonomous Navigation)
- **Status Implementasi**: `STUB/MONITOR`
- **Paket ROS 2**: [`diffbot_nav2_patrol`](../../../src/diffbot_nav2_patrol)
- **Executable / Launch**: `patrol_client`
- **Versi PDF**: [project_13_warehouse_nav2_patrol.pdf](../../pdf/project_13_warehouse_nav2_patrol.pdf)

> **Catatan Status**: Bug logika kritis pada patrol_client_node.py (tidak mengecek _active & server_is_ready, serta orientasi yaw selalu 0) telah diperbaiki. Lolos build, py_compile, dan smoke-test ActionClient di Jetson Nano; Nav2 stack berjalan offload di Docker PC (root@dimas).

---

## 1. Tujuan Proyek

ActionClient Nav2 (NavigateToPose) yang menjalankan patroli siklik melintasi 4 waypoint gudang pada frame 'map' secara berurutan, menunggu hasil tiap goal sebelum mengirim waypoint berikutnya.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan patrol_client (ActionClient ringan) di Jetson Nano yang mengirim misi waypoint melalui action /navigate_to_pose ke Docker PC. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo + Nav2 stack lengkap (map_server, amcl, planner_server, controller_server, bt_navigator, recoveries_server). |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `patrol_client_node (diffbot_nav2_patrol.patrol_client_node:main) [Jetson Nano]`
- `bt_navigator / Nav2 stack [Docker PC offload]`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| *(tidak ada topik publish)* | - | - | - |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| *(tidak ada topik subscribe)* | - | - | - |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `Action Client: /navigate_to_pose` | `nav2_msgs/action/NavigateToPose` | Mengirim 4 waypoint patroli (x, y, yaw) siklik pada frame map |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `waypoints (internal)` | `list[(x,y,yaw)]` | `(1,0,0), (1,1.5,1.57), (0,1.5,3.14), (0,0,0)` | Daftar 4 titik patroli siklik |

### TF2 Frame & Catatan QoS
- **TF Frames**: `map --(AMCL)--> odom --> base_link`
- **Catatan QoS**: ROS 2 Action berjalan di atas service & topic Reliable. Pastikan nav2_msgs terinstal di kedua host (sudah terkonfirmasi terinstal di Jetson Nano).

### Graf ROS 2 (ASCII)
```text
[Jetson: patrol_client_node] ==(Action: /navigate_to_pose)==> [Docker PC: Nav2 bt_navigator]
[Docker PC: Nav2] --(/cmd_vel)--> [Docker PC: Gazebo DiffBot]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_nav2_patrol
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# [Docker PC root@dimas] Jalankan Gazebo + Nav2 bringup + set Initial Pose AMCL
# [Jetson Nano] Jalankan client patroli Nav2:
ros2 run diffbot_nav2_patrol patrol_client
# Cek ketersediaan action server:
ros2 action list | grep navigate_to_pose
```

### Contoh Output yang Diharapkan
```text
[INFO] [patrol_client_node]: Kirim waypoint #1: (1.0, 0.0, yaw=0.00)
[INFO] [patrol_client_node]: Waypoint #1 selesai
[INFO] [patrol_client_node]: Kirim waypoint #2: (1.0, 1.5, yaw=1.57)
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika muncul log 'Menunggu Nav2 action server /navigate_to_pose...', pastikan lifecycle Nav2 di Docker PC sudah ACTIVE dan Initial Pose AMCL sudah diset.
- Jika goal ditolak Nav2, pastikan koordinat waypoint berada di area free (bukan obstacle/inflation) pada peta aktif.

---

## 6. Hasil Audit & Perbaikan Kode

- Menambahkan guard 'if self._active: return' dan 'if not self._client.server_is_ready(): return' agar tidak membombardir goal tiap 2 detik.
- Memperbaiki konversi orientasi yaw ke quaternion (z=sin(yaw/2), w=cos(yaw/2)) dan menghapus baris duplikat self._active = False.

---

## 7. Catatan Sim-to-Real

Untuk operasional gudang nyata, simpan koordinat waypoint di file YAML eksternal, tangani status GoalStatus (SUCCEEDED vs ABORTED/CANCELED), dan tambahkan retry/fallback ke docking station saat gagal.
