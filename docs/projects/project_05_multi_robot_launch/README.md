# Proyek #05 — Launch File Multi-Robot Namespace

- **Level**: Level 1 - Dasar (Core ROS 2)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`multi_robot_launch`](../../../src/multi_robot_launch)
- **Executable / Launch**: `(launch) multi_turtle.launch.py`
- **Versi PDF**: [project_05_multi_robot_launch.pdf](../../pdf/project_05_multi_robot_launch.pdf)

> **Catatan Status**: Bug kritis setup.py yang tidak mendaftarkan resource ament index dan package.xml telah diperbaiki sehingga 'ros2 launch multi_robot_launch multi_turtle.launch.py' dapat ditemukan dan dieksekusi.

---

## 1. Tujuan Proyek

Menjalankan beberapa instansi robot dalam satu file launch Python dengan isolasi namespace (/bot_a dan /bot_b), remapping topik terpisah, serta injeksi variabel lingkungan ROS_DOMAIN_ID.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan launch file multi-robot atau mengirim perintah kontrol terpisah ke /bot_a/turtle1/cmd_vel dan /bot_b/turtle1/cmd_vel. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Opsional: menjalankan jendela GUI multi-turtlesim di Docker PC (X11/VNC) sambil dikendalikan dari Jetson Nano. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `/bot_a/sim (turtlesim/turtlesim_node)`
- `/bot_b/sim (turtlesim/turtlesim_node)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/bot_a/turtle1/pose` | `turtlesim/msg/Pose` | Reliable (depth=10) | Pose robot A terisolasi dalam namespace /bot_a |
| `/bot_b/turtle1/pose` | `turtlesim/msg/Pose` | Reliable (depth=10) | Pose robot B terisolasi dalam namespace /bot_b |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/bot_a/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Kontrol kecepatan khusus robot A |
| `/bot_b/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Kontrol kecepatan khusus robot B |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `Server: /bot_a/spawn, /bot_b/spawn` | `turtlesim/srv/Spawn` | Service bawaan terisolasi per namespace |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `ros_domain_id` | `launch argument` | `env ROS_DOMAIN_ID (default '0')` | Mengatur ROS_DOMAIN_ID via SetEnvironmentVariable |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Tidak menggunakan TF2; pola namespace ini menjadi dasar multi-AMR dengan TF prefix.`
- **Catatan QoS**: Default Reliable depth=10. Isolasi namespace mencegah tabrakan topik /cmd_vel antar robot pada domain DDS yang sama.

### Graf ROS 2 (ASCII)
```text
[multi_turtle.launch.py (ROS_DOMAIN_ID=0)]
  |-- namespace /bot_a --> /bot_a/sim (/bot_a/turtle1/cmd_vel, /bot_a/turtle1/pose)
  |-- namespace /bot_b --> /bot_b/sim (/bot_b/turtle1/cmd_vel, /bot_b/turtle1/pose)
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select multi_robot_launch
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan launch file multi-robot:
ros2 launch multi_robot_launch multi_turtle.launch.py ros_domain_id:=0
# Verifikasi isolasi node & topik:
ros2 node list
ros2 topic list | grep -E 'bot_a|bot_b'
# Gerakkan bot_a saja tanpa mengganggu bot_b:
ros2 topic pub --once /bot_a/turtle1/cmd_vel geometry_msgs/msg/Twist '{linear: {x: 1.5}}'
```

### Contoh Output yang Diharapkan
```text
ros2 node list menampilkan /bot_a/sim dan /bot_b/sim secara terpisah; perintah ke /bot_a/turtle1/cmd_vel hanya menggerakkan robot A.
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika muncul 'Package multi_robot_launch not found', pastikan sudah menjalankan colcon build setelah perbaikan setup.py dan source install/setup.bash.
- Di mode headless SSH tanpa X11, jalankan launch di Docker PC atau gunakan xvfb-run untuk pengujian otomatis.

---

## 6. Hasil Audit & Perbaikan Kode

- Menambahkan data_files ament resource index dan package.xml pada setup.py (sebelumnya paket tidak terdeteksi ros2 launch).
- Mengaktifkan SetEnvironmentVariable('ROS_DOMAIN_ID', domain_id) pada multi_turtle.launch.py dan menambah exec_depend launch/launch_ros.

---

## 7. Catatan Sim-to-Real

Pola namespace + launch argument ini langsung dipakai saat mengoperasikan armada 2+ AMR nyata (Proyek #18), ditambah konfigurasi frame_prefix TF2 agar frame odom/base_link antar robot tidak bentrok.
