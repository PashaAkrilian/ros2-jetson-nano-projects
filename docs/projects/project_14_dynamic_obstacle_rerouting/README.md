# Proyek #14 — Dynamic Obstacle Rerouting

- **Level**: Level 3 - Lanjut (Nav2 Costmap & Recovery)
- **Status Implementasi**: `STUB/MONITOR`
- **Paket ROS 2**: [`diffbot_nav2_reroute`](../../../src/diffbot_nav2_reroute)
- **Executable / Launch**: `reroute_monitor`
- **Versi PDF**: [project_14_dynamic_obstacle_rerouting.pdf](../../pdf/project_14_dynamic_obstacle_rerouting.pdf)

> **Catatan Status**: Bug NameError 'last_high' -> 'self.last_high' telah diperbaiki. Paket lolos build, py_compile, dan smoke-test costmap/cmd_vel di Jetson Nano; Nav2 local costmap & replanning dijalankan di Docker PC.

---

## 1. Tujuan Proyek

Node pemantau (reroute_monitor) untuk mendeteksi lonjakan sel berisiko tinggi (nilai >= 80) pada /local_costmap/costmap serta transisi status gerak /cmd_vel (MOVE, STOP, STOP/RECOVERY) saat Nav2 melakukan replanning terhadap rintangan dinamis.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan reroute_monitor di Jetson Nano sebagai edge observer ringan terhadap perilaku replanning dan recovery Nav2. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo dengan rintangan dinamis + Nav2 (local/global costmap, DWB/TEB controller, dan behavior tree replanning). |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `reroute_monitor_node (diffbot_nav2_reroute.reroute_monitor_node:main) [Jetson Nano]`
- `local_costmap / controller_server / bt_navigator [Docker PC offload]`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `(log stdout)` | `ROS 2 Logger INFO` | - | Log perubahan sel costmap >=80 (delta >=25) dan state cmd_vel |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/local_costmap/costmap` | `nav_msgs/msg/OccupancyGrid` | Reliable (depth=10) | Costmap lokal dinamis Nav2 |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Kecepatan keluaran Nav2 untuk deteksi transisi MOVE/STOP/RECOVERY |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Monitoring pasif performa rerouting Nav2 |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `threshold internal` | `const` | `cost >= 80, delta >= 25 sel` | Filter hysteresis agar log tidak banjir |

### TF2 Frame & Catatan QoS
- **TF Frames**: `odom -> base_link (frame lokal rolling window /local_costmap).`
- **Catatan QoS**: Default Reliable depth=10 pada /local_costmap/costmap dan /cmd_vel. Perhatikan frekuensi publish local_costmap agar tidak membebani Wi-Fi Jetson.

### Graf ROS 2 (ASCII)
```text
[Docker PC: Nav2 Local Costmap] --(/local_costmap/costmap)--> [Jetson: reroute_monitor_node]
[Docker PC: Nav2 Controller]    --(/cmd_vel)----------------> [Jetson: reroute_monitor_node]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_nav2_reroute
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# [Docker PC root@dimas] Jalankan Gazebo + Nav2 + spawn rintangan dinamis di jalur robot
# [Jetson Nano] Jalankan monitor rerouting:
ros2 run diffbot_nav2_reroute reroute_monitor
```

### Contoh Output yang Diharapkan
```text
[INFO] [reroute_monitor_node]: Local costmap high-risk cells: 142
[INFO] [reroute_monitor_node]: Cmd state: STOP/RECOVERY (vx=0.0, wz=0.45)
[INFO] [reroute_monitor_node]: Cmd state: MOVE (vx=0.18, wz=-0.22)
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika /local_costmap/costmap tidak terpublikasi, cek parameter publish_frequency pada nav2_params.yaml di Docker PC.
- Pastikan obstacle_layer pada local_costmap menyertakan clearing: true agar jejak rintangan bergerak terhapus setelah lewat.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki bug NameError 'last_high' -> 'self.last_high' di costmap_cb() dan typo tanda baca log.
- Menghapus dependensi std_msgs tidak terpakai dan melengkapi metadata package.xml/setup.py.

---

## 7. Catatan Sim-to-Real

Di lingkungan fisik dengan manusia/forklift bergerak, kombinasikan obstacle_layer LiDAR dengan voxel_layer kamera kedalaman (Proyek #15) dan atur inflation_radius sesuai jarak pengereman aktual.
