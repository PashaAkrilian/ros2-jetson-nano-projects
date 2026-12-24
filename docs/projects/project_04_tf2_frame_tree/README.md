# Proyek #04 — TF2 Static & Dynamic Frame Tree

- **Level**: Level 1 - Dasar (Core ROS 2)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`tf2_frame_tree`](../../../src/tf2_frame_tree)
- **Executable / Launch**: `odom_broadcaster`
- **Versi PDF**: [project_04_tf2_frame_tree.pdf](../../pdf/project_04_tf2_frame_tree.pdf)

> **Catatan Status**: Node odom_broadcaster terverifikasi dan telah dilengkapi launch file tf2_frame_tree.launch.py yang menayangkan transform statis base_link -> lidar_link dan base_link -> camera_link (sintaks Foxy).

---

## 1. Tujuan Proyek

Membangun pohon transformasi koordinat TF2 lengkap: transform dinamis odom -> base_link pada 20 Hz (lintasan melingkar radius 1.5 m) serta transform statis base_link -> lidar_link dan base_link -> camera_link.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan odom_broadcaster dan static_transform_publisher melalui launch file secara lokal di Jetson Nano untuk memverifikasi rantai TF2 lintas node. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Opsional: visualisasi pohon TF 3D menggunakan RViz2 di Docker PC (ROS_DOMAIN_ID=0) atau menghasilkan diagram PDF dengan tf2_tools view_frames.py. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `odom_broadcaster (tf2_frame_tree.odom_broadcaster:main)`
- `base_to_lidar_tf (tf2_ros static_transform_publisher)`
- `base_to_camera_tf (tf2_ros static_transform_publisher)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/tf` | `tf2_msgs/msg/TFMessage` | Reliable / Volatile | Transform dinamis odom -> base_link (20 Hz) |
| `/tf_static` | `tf2_msgs/msg/TFMessage` | Reliable / TransientLocal | Transform statis base_link -> lidar_link & camera_link |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| *(tidak ada topik subscribe)* | - | - | - |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Transformasi dikonsumsi via tf2_ros Buffer/TransformListener |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `launch static args` | `positional (Foxy)` | `lidar:(0.10,0,0.18), camera:(0.18,0,0.12)` | Offset pemasangan sensor terhadap base_link |

### TF2 Frame & Catatan QoS
- **TF Frames**: `odom --(dinamis 20Hz)--> base_link --(statis)--> lidar_link & camera_link`
- **Catatan QoS**: /tf memakai Volatile sedangkan /tf_static wajib TransientLocal agar subscriber yang menyala belakangan tetap menerima transform statis.

### Graf ROS 2 (ASCII)
```text
          [odom]
            |  (dinamis 20 Hz via odom_broadcaster)
            v
       [base_link]
       /         \
 (statis)       (statis)
     v             v
[lidar_link]  [camera_link]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select tf2_frame_tree
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan seluruh TF tree (dinamis + statis):
ros2 launch tf2_frame_tree tf2_frame_tree.launch.py
# Terminal 2: Verifikasi transform odom -> lidar_link:
ros2 run tf2_ros tf2_echo odom lidar_link
# Verifikasi transform base_link -> camera_link:
ros2 run tf2_ros tf2_echo base_link camera_link
```

### Contoh Output yang Diharapkan
```text
tf2_echo odom lidar_link menampilkan translasi dinamis (berubah halus mengikuti lintasan melingkar berradius ~1.5 m + offset lidar z=0.18 m) dan rotasi quaternion yang valid.
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Di ROS 2 Foxy, static_transform_publisher menggunakan 8 argumen posisional (x y z yaw pitch roll parent child), bukan flag --x/--y seperti ROS 2 Humble.
- Jika muncul error 'Could not find a connection between odom and lidar_link', pastikan clock kedua host tersinkronisasi (NTP/chrony) dan ROS_DOMAIN_ID=0 sama.

---

## 6. Hasil Audit & Perbaikan Kode

- Menambahkan launch/tf2_frame_tree.launch.py untuk melengkapi static TF lidar_link dan camera_link.
- Memperbarui setup.py agar menginstal direktori launch/ serta menambah exec_depend launch & launch_ros di package.xml.

---

## 7. Catatan Sim-to-Real

Kesalahan kecil pada tanda/offset transform base_link -> lidar_link atau camera_link akan menyebabkan peta SLAM berputar atau proyeksi obstacle meleset di Nav2. Selalu ukur offset fisik dengan akurasi milimeter.
