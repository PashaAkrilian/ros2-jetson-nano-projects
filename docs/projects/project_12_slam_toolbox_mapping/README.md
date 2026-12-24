# Proyek #12 — 2D SLAM Mapping (SLAM Toolbox)

- **Level**: Level 3 - Lanjut (SLAM & Pemetaan)
- **Status Implementasi**: `STUB/MONITOR`
- **Paket ROS 2**: [`diffbot_slam_helper`](../../../src/diffbot_slam_helper)
- **Executable / Launch**: `map_monitor`
- **Versi PDF**: [project_12_slam_toolbox_mapping.pdf](../../pdf/project_12_slam_toolbox_mapping.pdf)

> **Catatan Status**: Bug NameError '{know}' -> '{known}' di map_monitor_node.py telah diperbaiki. Paket lolos build, py_compile, dan smoke-test OccupancyGrid di Jetson Nano. SLAM Toolbox (slam_toolbox) berjalan sebagai offload di Docker PC (root@dimas).

---

## 1. Tujuan Proyek

Node edge monitor ringan (map_monitor) untuk memantau pertumbuhan peta 2D OccupancyGrid (/map) dari SLAM Toolbox: melaporkan dimensi grid (WxH), resolusi (m/px), dan jumlah sel terpetakan (known cells) setiap kali ukuran peta berubah.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan map_monitor di Jetson Nano untuk memantau progres pemetaan tanpa menguras RAM 3.9 GiB. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo + slam_toolbox (online_async_launch.py) yang melakukan scan-matching, loop closure, TF map -> odom, dan mempublikasikan /map. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `map_monitor_node (diffbot_slam_helper.map_monitor_node:main) [Jetson Nano]`
- `async_slam_toolbox_node [Docker PC offload]`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `(log stdout)` | `ROS 2 Logger INFO` | - | Log pembaruan ukuran peta & rasio known cells |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/map` | `nav_msgs/msg/OccupancyGrid` | Reliable (depth=10) | Peta 2D hasil SLAM Toolbox (-1 unknown, 0 free, 100 occupied) |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `PC Offload: /slam_toolbox/save_map` | `slam_toolbox/srv/SaveMap` | Menyimpan peta hasil pemetaan di Docker PC |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `-` | `-` | `-` | Node monitor memakai topik standar /map |

### TF2 Frame & Catatan QoS
- **TF Frames**: `map --(SLAM Toolbox di PC)--> odom --> base_link --> lidar_link`
- **Catatan QoS**: SLAM Toolbox menerbitkan /map dengan Reliable + TransientLocal; subscriber Volatile depth=10 menerima setiap pembaruan peta berkala. Jika ingin langsung menerima peta statis lama tanpa menunggu update, aktifkan DurabilityPolicy.TRANSIENT_LOCAL.

### Graf ROS 2 (ASCII)
```text
[Docker PC: Gazebo + slam_toolbox] --(/map: OccupancyGrid)--> [Jetson: map_monitor_node]
[Docker PC: slam_toolbox] --(/tf: map->odom)--> [TF2 Tree]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_slam_helper
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# [Docker PC root@dimas]:
# ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true
# [Jetson Nano]: Jalankan monitor peta:
ros2 run diffbot_slam_helper map_monitor
# [Docker PC] Simpan peta setelah eksplorasi selesai:
# ros2 run nav2_map_server map_saver_cli -f ~/maps/warehouse_map
```

### Contoh Output yang Diharapkan
```text
[INFO] [map_monitor_node]: Map update: 384x384 @ 0.050m/px | known cells: 41280/147456
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Paket slam_toolbox tidak terinstal di Jetson Nano (terkonfirmasi saat audit) demi menjaga RAM < 3.9 GiB; selalu jalankan di Docker PC.
- Jika /map tidak muncul di Jetson, pastikan firewall/DDS multicast terbuka dan ROS_DOMAIN_ID=0 sama di kedua mesin.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki bug NameError '{know}' -> '{known}' pada map_monitor_node.py.
- Membersihkan dependensi std_msgs tidak terpakai dan melengkapi metadata package.xml/setup.py.

---

## 7. Catatan Sim-to-Real

Kualitas peta SLAM sangat dipengaruhi drift odometri dan ketepatan TF base_link -> lidar_link; saat berpindah ke robot fisik, kurangi kecepatan putar selama pemetaan awal untuk memaksimalkan loop closure.
