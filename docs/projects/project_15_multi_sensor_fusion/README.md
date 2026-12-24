# Proyek #15 — Multi-Sensor Fusion (LiDAR + Depth Camera)

- **Level**: Level 3 - Lanjut (Persepsi Multi-Sensor)
- **Status Implementasi**: `STUB/MONITOR`
- **Paket ROS 2**: [`diffbot_sensor_fusion`](../../../src/diffbot_sensor_fusion)
- **Executable / Launch**: `fusion_monitor`
- **Versi PDF**: [project_15_multi_sensor_fusion.pdf](../../pdf/project_15_multi_sensor_fusion.pdf)

> **Catatan Status**: Paket diffbot_sensor_fusion tersedia di src/ dan telah dibersihkan (memperbaiki bug AttributeError msg.range_main -> msg.range_min dan msg.heigth -> msg.height, serta menerapkan SensorDataQoS). Fusi berat pointcloud/voxel/costmap dijalankan sebagai offload di Docker PC (root@dimas).

---

## 1. Tujuan Proyek

Node edge monitor (fusion_monitor) yang mengawasi kesehatan dan keselarasan dua aliran sensor utama—LiDAR 2D (/scan) dan kamera kedalaman (/camera/depth/image_raw)—melaporkan jarak minimum valid LiDAR serta resolusi dan encoding citra kedalaman setiap 2 detik.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan fusion_monitor ringan di Jetson Nano untuk memverifikasi ketersediaan stream LiDAR + Depth Camera tanpa memproses PointCloud2 berat di RAM 3.9 GiB. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo dengan plugin LiDAR + RGB-D Depth Camera, depthimage_to_laserscan / pointcloud_to_laserscan, atau Nav2 VoxelLayer/STVL untuk fusi 3D. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `fusion_monitor_node (diffbot_sensor_fusion.fusion_monitor_node:main) [Jetson Nano]`
- `Gazebo RGB-D + LiDAR / Nav2 VoxelLayer [Docker PC offload]`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `(log stdout)` | `ROS 2 Logger INFO` | - | Status berkala 0.5 Hz: LiDAR min (m) dan Depth WxH (encoding) |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | SensorDataQoS (BestEffort) | Stream jarak LiDAR 2D |
| `/camera/depth/image_raw` | `sensor_msgs/msg/Image` | SensorDataQoS (BestEffort) | Stream citra kedalaman (misal 32FC1 / 16UC1) |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Monitoring kesehatan stream multi-sensor |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `scan_topic` | `string` | `'/scan'` | Topik LaserScan LiDAR |
| `depth_topic` | `string` | `'/camera/depth/image_raw'` | Topik citra depth camera |

### TF2 Frame & Catatan QoS
- **TF Frames**: `base_link -> lidar_link & base_link -> camera_link -> camera_depth_optical_frame`
- **Catatan QoS**: Kedua subscriber memakai qos_profile_sensor_data (BestEffort) agar kompatibel dengan Gazebo sensor plugins dan mencegah backlog antrean citra depth.

### Graf ROS 2 (ASCII)
```text
[Docker PC: Gazebo LiDAR]   --(/scan, SensorDataQoS)-----------------> [Jetson: fusion_monitor_node]
[Docker PC: Gazebo Depth]   --(/camera/depth/image_raw, SensorData)--> [Jetson: fusion_monitor_node]
[Docker PC: VoxelLayer/Fusion] <--- (Offload komputasi pointcloud berat di PC)
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_sensor_fusion
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan monitor fusi LiDAR + Depth di Jetson Nano:
ros2 run diffbot_sensor_fusion fusion_monitor --ros-args -p scan_topic:=/scan -p depth_topic:=/camera/depth/image_raw
# Cek tipe QoS stream dari Docker PC:
ros2 topic info /camera/depth/image_raw -v
```

### Contoh Output yang Diharapkan
```text
[INFO] [fusion_monitor_node]: Fusion status | LiDAR min: 0.84m | Depth: 640x480 (32FC1)
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika Depth selalu tampil 'N/A', periksa nama topik depth di Docker PC ('ros2 topic list | grep depth') dan kirim ulang lewat parameter depth_topic.
- Hindari menjalankan konversi PointCloud2 resolusi penuh di Jetson Nano 4GB untuk mencegah OOM; selalu offload ke Docker PC atau lakukan downsampling.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki AttributeError 'msg.range_main' -> 'msg.range_min' dan 'msg.heigth' -> 'msg.height'.
- Memperbaiki format log ('m' dan tanda kurung tutup) serta mengganti QoS kedua subscriber ke qos_profile_sensor_data.
- Menghapus dependensi nav_msgs tidak terpakai pada package.xml.

---

## 7. Catatan Sim-to-Real

Fusi LiDAR + Depth Camera mengatasi keterbatasan masing-masing sensor (LiDAR 2D tak melihat meja menggantung, kamera depth rentan sinar matahari/kaca). Kalibrasi ekstrinsik TF antar sensor dan sinkronisasi waktu (ApproximateTimeSynchronizer) sangat krusial di robot fisik.
