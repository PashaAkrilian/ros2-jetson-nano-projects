# Proyek #18 — Fleet Dispatch Simulator (2+ AMR)

- **Level**: Level 3 - Lanjut (Koordinasi Armada)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_fleet_dispatch`](../../../src/diffbot_fleet_dispatch)
- **Executable / Launch**: `fleet_dispatcher`
- **Versi PDF**: [project_18_fleet_dispatch_amr.pdf](../../pdf/project_18_fleet_dispatch_amr.pdf)

> **Catatan Status**: Kode fleet_dispatcher_node.py bersih; lolos py_compile, colcon build, dan uji arbitrase antrean FIFO + deadlock guard untuk amr_1 & amr_2 secara langsung di Jetson Nano.

---

## 1. Tujuan Proyek

Koordinator armada (fleet dispatcher) untuk 2+ AMR yang mengelola akses eksklusif koridor sempit menggunakan antrean FIFO: menerima permintaan ENTER_CORRIDOR / RELEASE_CORRIDOR dan menerbitkan izin GO_CORRIDOR, WAIT_DEADLOCK_GUARD, atau STANDBY per robot.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan fleet_dispatcher secara penuh di Jetson Nano sebagai edge traffic controller berlatensi rendah (siklus penjadwalan 1.5 detik). |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan simulasi multi-AMR (namespace /amr_1, /amr_2 di Gazebo + Nav2) yang mengirim /<amr>/zone_request dan mematuhi /<amr>/dispatch_cmd. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `fleet_dispatcher_node (diffbot_fleet_dispatch.fleet_dispatcher_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/amr_1/dispatch_cmd` | `std_msgs/msg/String` | Reliable (depth=10) | Perintah status untuk AMR 1: GO_CORRIDOR | WAIT_DEADLOCK_GUARD | STANDBY |
| `/amr_2/dispatch_cmd` | `std_msgs/msg/String` | Reliable (depth=10) | Perintah status untuk AMR 2 |
| `/fleet/zone_status` | `std_msgs/msg/String` | Reliable (depth=10) | Ringkasan pemilik koridor aktif & isi antrean FIFO |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/amr_1/zone_request` | `std_msgs/msg/String` | Reliable (depth=10) | Permintaan masuk/keluar koridor dari AMR 1 |
| `/amr_2/zone_request` | `std_msgs/msg/String` | Reliable (depth=10) | Permintaan masuk/keluar koridor dari AMR 2 |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Protokol arbitrase berbasis pesan teks deterministik |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `robots (internal)` | `list[str]` | `['amr_1', 'amr_2']` | Daftar ID armada yang dikelola dispatcher |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Koordinasi logis level armada; navigasi masing-masing AMR di PC memakai namespace TF terpisah.`
- **Catatan QoS**: Reliable depth=10 wajib digunakan agar sinyal ENTER_CORRIDOR dan RELEASE_CORRIDOR tidak hilang di jaringan.

### Graf ROS 2 (ASCII)
```text
[amr_1] --(/amr_1/zone_request)--> [Jetson: fleet_dispatcher_node] --(/amr_1/dispatch_cmd)--> [amr_1]
[amr_2] --(/amr_2/zone_request)--> [Jetson: fleet_dispatcher_node] --(/amr_2/dispatch_cmd)--> [amr_2]
                                   [Jetson: fleet_dispatcher_node] --(/fleet/zone_status)---> [Monitor]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_fleet_dispatch
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Terminal 1: Jalankan fleet dispatcher
ros2 run diffbot_fleet_dispatch fleet_dispatcher
# Terminal 2: Simulasikan kedua AMR meminta koridor bersamaan:
ros2 topic pub --once /amr_1/zone_request std_msgs/msg/String "{data: 'ENTER_CORRIDOR'}"
ros2 topic pub --once /amr_2/zone_request std_msgs/msg/String "{data: 'ENTER_CORRIDOR'}"
# Setelah amr_1 selesai, lepaskan koridor agar amr_2 masuk:
ros2 topic pub --once /amr_1/zone_request std_msgs/msg/String "{data: 'RELEASE_CORRIDOR'}"
```

### Contoh Output yang Diharapkan
```text
[INFO] [fleet_dispatcher_node]: Fleet status | owner=amr_1 queue=['amr_2']
(amr_1 menerima GO_CORRIDOR, amr_2 menerima WAIT_DEADLOCK_GUARD)
Setelah RELEASE_CORRIDOR dari amr_1:
[INFO] [fleet_dispatcher_node]: Fleet status | owner=amr_2 queue=[]
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika koridor terkunci permanen karena satu AMR terputus sebelum mengirim RELEASE_CORRIDOR, kirim RELEASE_CORRIDOR manual atau tambahkan lease-timeout pada pengembangan lanjut.
- Pastikan penulisan string perintah persis 'ENTER_CORRIDOR' atau 'RELEASE_CORRIDOR' (case-insensitive di kode).

---

## 6. Hasil Audit & Perbaikan Kode

- Menghapus dependensi geometry_msgs tidak terpakai pada package.xml dan melengkapi metadata package.xml/setup.py.

---

## 7. Catatan Sim-to-Real

Untuk armada gudang nyata, tambahkan heartbeat/lease timeout per AMR agar robot yang mati mendadak tidak menyebabkan deadlock permanen, serta perluas daftar zona dari satu koridor ke graf persimpangan.
