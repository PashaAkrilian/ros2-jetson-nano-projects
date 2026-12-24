# Proyek #03 — Custom Message Logger & Plotter (.msg/.srv, CSV/rosbag)

- **Level**: Level 1 - Dasar (Core ROS 2)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`robot_telemetry_interfaces`](../../../src/robot_telemetry_interfaces), [`telemetry_logger`](../../../src/telemetry_logger)
- **Executable / Launch**: `telemetry_publisher`, `telemetry_logger`
- **Versi PDF**: [project_03_custom_telemetry_logger.pdf](../../pdf/project_03_custom_telemetry_logger.pdf)

> **Catatan Status**: Bug kritis typo field 'bool succes' -> 'bool success' pada ResetLogger.srv telah diperbaiki dan dibangun ulang dengan colcon. Verifikasi pub-sub, penulisan CSV, dan service /reset_telemetry_log berjalan bersih di Jetson Nano.

---

## 1. Tujuan Proyek

Mendefinisikan antarmuka ROS 2 kustom Telemetry.msg dan ResetLogger.srv (paket CMake rosidl), dilengkapi publisher telemetri simulasi baterai/suhu/kecepatan dan node logger CSV dengan layanan reset log daring serta dukungan perekaman rosbag2.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan telemetry_publisher dan telemetry_logger secara penuh di Jetson Nano, menulis CSV ke disk lokal dan melayani service /reset_telemetry_log. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Opsional: analisis plotting offline (PlotJuggler / matplotlib / ros2 bag play) dari file CSV atau direktori rosbag2. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `telemetry_publisher (telemetry_logger.telemetry_publisher:main)`
- `telemetry_logger (telemetry_logger.logger_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/robot_telemetry` | `robot_telemetry_interfaces/msg/Telemetry` | Reliable (depth=10) | Stream telemetri 2 Hz (stamp, robot_id, battery_voltage, motor_temp_c, linear_speed) |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/robot_telemetry` | `robot_telemetry_interfaces/msg/Telemetry` | Reliable (depth=10) | Dicatat ke file CSV pada setiap pesan masuk |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `Server: /reset_telemetry_log` | `robot_telemetry_interfaces/srv/ResetLogger` | Mengosongkan ulang file CSV bila clear_csv=true |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `csv_path` | `string` | `'/home/jetson/Documents/ros2_ws/telemetry_log.csv'` | Lokasi output file CSV telemetri |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Tidak menggunakan TF2.`
- **Catatan QoS**: Reliable depth=10 agar tidak ada sampel telemetri yang hilang saat logging ke CSV maupun rosbag2.

### Graf ROS 2 (ASCII)
```text
[telemetry_publisher] --(/robot_telemetry)--> [telemetry_logger] --> (telemetry_log.csv)
[ros2 service call] ==(/reset_telemetry_log)==> [telemetry_logger]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select robot_telemetry_interfaces telemetry_logger
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Verifikasi definisi interface:
ros2 interface show robot_telemetry_interfaces/msg/Telemetry
ros2 interface show robot_telemetry_interfaces/srv/ResetLogger
# Terminal 1: Publisher telemetri
ros2 run telemetry_logger telemetry_publisher
# Terminal 2: Logger CSV
ros2 run telemetry_logger telemetry_logger --ros-args -p csv_path:=/tmp/telemetry_log.csv
# Terminal 3: Uji service reset CSV & rekam rosbag2
ros2 service call /reset_telemetry_log robot_telemetry_interfaces/srv/ResetLogger "{clear_csv: true}"
ros2 bag record /robot_telemetry -o /tmp/telemetry_bag
```

### Contoh Output yang Diharapkan
```text
File CSV terisi baris dengan header:
sec,nanosec,robot_id,battery_voltage,motor_temp_c,linear_speed
Service call mengembalikan: response.success=True, message='CSV di-reset: /tmp/telemetry_log.csv'
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika muncul ModuleNotFoundError untuk robot_telemetry_interfaces, pastikan 'colcon build --symlink-install' sukses dan jalankan 'source install/setup.bash'.
- Setelah mengubah .msg/.srv, selalu rebuild paket interface agar binding Python rosidl diperbarui.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki typo kritis di ResetLogger.srv: 'bool succes' -> 'bool success' agar cocok dengan logger_node.py.
- Membersihkan dependensi tidak terpakai (std_srvs) dan memperbarui metadata package.xml/setup.py.

---

## 7. Catatan Sim-to-Real

Pada robot nyata, mengganti sumber angka dummy di telemetry_publisher dengan pembacaan ADC baterai dan sensor suhu motor (I2C/CAN) menjaga kontrak pesan Telemetry.msg tetap identik tanpa mengubah pipeline logger maupun plotter.
