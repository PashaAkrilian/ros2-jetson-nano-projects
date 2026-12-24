# Proyek #19 — Search & Rescue + Frontier Exploration

- **Level**: Level 3 - Lanjut (Eksplorasi Otonom)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_frontier_rescue`](../../../src/diffbot_frontier_rescue)
- **Executable / Launch**: `frontier_rescue`
- **Versi PDF**: [project_19_search_rescue_frontier.pdf](../../pdf/project_19_search_rescue_frontier.pdf)

> **Catatan Status**: Kode frontier_rescue_node.py bersih; lolos py_compile, colcon build, serta uji deteksi frontier OccupancyGrid dan logging target /rescue/detections secara langsung di Jetson Nano.

---

## 1. Tujuan Proyek

Node eksplorasi frontier dan pencatatan misi SAR: memindai OccupancyGrid (/map) untuk menemukan sel bebas (0) yang bertetangga dengan sel belum diketahui (-1), mempublikasikan kandidat titik eksplorasi (/explore/goal_candidate), serta mencatat deteksi korban/target unik (/rescue/detections -> /rescue/report).

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan frontier_rescue secara langsung di Jetson Nano (sampling grid stride=2 menjaga CPU dan memori tetap hemat pada peta berukuran besar). |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo + SLAM Toolbox (/map) + Nav2 (mengeksekusi goal eksplorasi) + detektor visual/termal yang mempublikasikan /rescue/detections. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `frontier_rescue_node (diffbot_frontier_rescue.frontier_rescue_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/explore/goal_candidate` | `geometry_msgs/msg/PoseStamped` | Reliable (depth=10) | Koordinat (x,y) kandidat frontier terpilih pada frame peta |
| `/rescue/report` | `std_msgs/msg/String` | Reliable (depth=10) | Laporan jumlah & label target SAR unik yang ditemukan |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/map` | `nav_msgs/msg/OccupancyGrid` | Reliable (depth=10) | Peta 2D dari SLAM Toolbox |
| `/rescue/detections` | `std_msgs/msg/String` | Reliable (depth=10) | Label deteksi target SAR dari subsistem persepsi |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Kandidat goal dapat dijembatani ke Nav2 /navigate_to_pose |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `stride internal` | `int` | `step = 2` | Subsampling grid 2x2 untuk efisiensi CPU di Jetson Nano |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Koordinat kandidat goal diterbitkan dalam frame msg.header.frame_id (default 'map').`
- **Catatan QoS**: Default Reliable depth=10 pada seluruh topik. Pada peta sangat besar (>1000x1000), pertimbangkan memperbesar step atau memakai NumPy vectorization.

### Graf ROS 2 (ASCII)
```text
[Docker PC: SLAM Toolbox] --(/map)---------------> [Jetson: frontier_rescue_node] --(/explore/goal_candidate)--> [Nav2]
[Persepsi / Detektor]     --(/rescue/detections)-> [Jetson: frontier_rescue_node] --(/rescue/report)-----------> [Operator]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_frontier_rescue
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Terminal 1: Jalankan frontier_rescue
ros2 run diffbot_frontier_rescue frontier_rescue
# Terminal 2: Uji pencatatan deteksi SAR:
ros2 topic pub --once /rescue/detections std_msgs/msg/String "{data: 'VICTIM_ZONE_A'}"
# Pantau laporan dan kandidat frontier:
ros2 topic echo /rescue/report
ros2 topic echo /explore/goal_candidate
```

### Contoh Output yang Diharapkan
```text
[INFO] [frontier_rescue_node]: Frontiers=24 | Next candidate=(1.45, -0.35) | Targets=0
[INFO] [frontier_rescue_node]: Rescue logged: TOTAL=1 | LATEST=VICTIM_ZONE_A
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika kandidat frontier tidak muncul, pastikan /map memiliki sel free (0) yang bersebelahan langsung dengan sel unknown (-1).
- Saat terhubung ke Nav2, filter kandidat frontier yang berada terlalu dekat dinding atau dalam inflation zone.

---

## 6. Hasil Audit & Perbaikan Kode

- Memverifikasi kode bebas bug sintaks/runtime serta melengkapi metadata package.xml dan setup.py.

---

## 7. Catatan Sim-to-Real

Implementasi saat ini memilih titik tengah daftar frontier; untuk misi SAR nyata gunakan clustering frontier (connected components) dan fungsi utilitas information-gain dibagi jarak tempuh robot.
