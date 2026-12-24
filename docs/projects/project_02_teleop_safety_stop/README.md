# Proyek #02 — Teleop + Safety Stop Filter

- **Level**: Level 1 - Dasar (Core ROS 2)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`turtle_teleop_safety`](../../../src/turtle_teleop_safety)
- **Executable / Launch**: `safety_filter`
- **Versi PDF**: [project_02_teleop_safety_stop.pdf](../../pdf/project_02_teleop_safety_stop.pdf)

> **Catatan Status**: Bug kritis indentasi publish_safe_cmd(), typo node 'sefety_filter', dan typo 'rclpy.shutdwon()' telah diperbaiki. Lolos py_compile, colcon build, dan smoke-test node di Jetson Nano.

---

## 1. Tujuan Proyek

Node filter keselamatan (command multiplexer/guard) yang membatasi kecepatan linear/angular dari teleop (/teleop_cmd_vel) dan menghentikan gerak maju otomatis ketika posisi robot mendekati batas aman arena [min_bound, max_bound].

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan safety_filter dan teleop keyboard secara lokal sebagai lapisan proteksi edge real-time berlatensi rendah (20 Hz). |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Opsional: menjalankan turtlesim_node (GUI) atau simulator Gazebo pengganti di Docker PC dengan ROS_DOMAIN_ID=0. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `safety_filter (turtle_teleop_safety.safety_filter:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Perintah kecepatan aman hasil clamping & boundary guard (20 Hz) |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/teleop_cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Input perintah teleop mentah dari operator |
| `/turtle1/pose` | `turtlesim/msg/Pose` | Reliable (depth=10) | Pose aktual untuk pengecekan zona batas arena |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Tidak menggunakan service/action; murni pipeline pub-sub deterministik |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `max_linear_speed` | `double` | `2.0` | Batas kecepatan linear maksimum (m/s atau unit/s) |
| `max_angular_speed` | `double` | `2.0` | Batas kecepatan sudut maksimum (rad/s) |
| `min_bound` | `double` | `1.2` | Batas bawah zona aman sumbu X/Y |
| `max_bound` | `double` | `9.8` | Batas atas zona aman sumbu X/Y |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Tidak menggunakan TF2 (monitoring batas berbasis Pose 2D).`
- **Catatan QoS**: Default Reliable depth=10. Pastikan remapping teleop menuju /teleop_cmd_vel agar tidak bentrok langsung dengan /turtle1/cmd_vel.

### Graf ROS 2 (ASCII)
```text
[teleop_key] --(/teleop_cmd_vel)--> [safety_filter] --(/turtle1/cmd_vel)--> [turtlesim_node]
[turtlesim_node] --(/turtle1/pose)--> [safety_filter]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select turtle_teleop_safety
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Terminal 1: Simulator
ros2 run turtlesim turtlesim_node
# Terminal 2: Safety Filter
ros2 run turtle_teleop_safety safety_filter
# Terminal 3: Teleop dengan remapping ke /teleop_cmd_vel
ros2 run turtlesim turtle_teleop_key --ros-args -r /turtle1/cmd_vel:=/teleop_cmd_vel
```

### Contoh Output yang Diharapkan
```text
Saat robot mendekati dinding (x <= 1.2 atau x >= 9.8 atau y <= 1.2 atau y >= 9.8) sambil diberi perintah maju, linear.x dipaksa menjadi 0.0 dan muncul log:
[WARN] [safety_filter]: SAFETY STOP aktif di pose (9.81, 5.54)
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika robot menabrak dinding tanpa terhenti, cek dengan 'ros2 topic info /turtle1/cmd_vel' apakah teleop langsung menerbitkan ke /turtle1/cmd_vel (lupa remap).
- Jika robot tidak bergerak sama sekali, pastikan /turtle1/pose sudah aktif karena filter menahan output (0,0) sebelum pose pertama diterima.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki bug indentasi kritis di publish_safe_cmd() sehingga output aman selalu dipublikasikan baik di zona normal maupun zona batas.
- Memperbaiki typo nama node ('sefety_filter' -> 'safety_filter'), topik relatif ('turtle1/cmd_vel' -> '/turtle1/cmd_vel'), dan 'rclpy.shutdwon()' -> 'rclpy.shutdown()'.

---

## 7. Catatan Sim-to-Real

Pola safety filter (mux/guard) ini identik dengan twist_mux atau collision monitor pada AMR nyata; pada hardware fisik perlu ditambahkan watchdog timeout (misal 0.5 detik tanpa perintah -> stop) serta emergency stop berbasis bumper/LiDAR.
