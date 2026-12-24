# Proyek #10 — PID Speed & Heading Controller

- **Level**: Level 2 - Menengah (Kontrol Klasik)
- **Status Implementasi**: `VERIFIED`
- **Paket ROS 2**: [`diffbot_pid_controller`](../../../src/diffbot_pid_controller)
- **Executable / Launch**: `pid_controller`
- **Versi PDF**: [project_10_pid_speed_heading.pdf](../../pdf/project_10_pid_speed_heading.pdf)

> **Catatan Status**: 3 bug runtime kritis (typo parameter terget_yaw, NameError err_v, AttributeError self.init_v/self.init_w) telah diperbaiki. Lolos py_compile, colcon build, dan smoke-test Odometry -> /cmd_vel di Jetson Nano.

---

## 1. Tujuan Proyek

Kontroler PID loop-ganda (kecepatan linear v dan heading yaw theta) yang membaca umpan balik dari /odometry/filtered, dilengkapi anti-windup clamping integral [-1.0, 1.0], pembungkusan sudut wrap_angle [-pi, pi], dan saturasi aktuator.

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | Menjalankan pid_controller secara real-time di Jetson Nano dengan seluruh gain Kp/Ki/Kd dapat dituning via ROS 2 parameters. |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | Docker PC (root@dimas): menjalankan Gazebo + EKF yang menerbitkan /odometry/filtered serta menerima /cmd_vel untuk evaluasi step-response. |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
- `pid_controller_node (diffbot_pid_controller.pid_controller_node:main)`

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Reliable (depth=10) | Sinyal kontrol linear.x [0, 0.6] m/s & angular.z [-1.5, 1.5] rad/s |

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
| `/odometry/filtered` | `nav_msgs/msg/Odometry` | Reliable (depth=10) | Feedback kecepatan linear.x & orientasi quaternion robot |

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
| `-` | `-` | Tuning gain melalui parameter ROS 2 saat startup |

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
| `target_speed / target_yaw` | `double` | `0.25 m/s / 0.0 rad` | Setpoint kecepatan maju dan sudut heading target |
| `kp_v, ki_v, kd_v` | `double` | `1.2, 0.1, 0.05` | Gain PID loop kecepatan linear |
| `kp_w, ki_w, kd_w` | `double` | `1.8, 0.05, 0.15` | Gain PID loop heading yaw |

### TF2 Frame & Catatan QoS
- **TF Frames**: `Yaw diekstrak dari quaternion pose pada frame odom (/odometry/filtered).`
- **Catatan QoS**: Reliable depth=10. Perhitungan dt menggunakan ROS clock (self.get_clock().now()) dengan guard dt <= 1e-4 untuk mencegah pembagian nol.

### Graf ROS 2 (ASCII)
```text
[Docker PC: Gazebo/EKF] --(/odometry/filtered)--> [Jetson: pid_controller_node]
[Jetson: pid_controller_node] --(/cmd_vel)------> [Docker PC: DiffBot Base]
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select diffbot_pid_controller
source install/setup.bash

# Jalankan & verifikasi:
export ROS_DOMAIN_ID=0
source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash
# Jalankan PID controller (target 0.25 m/s, heading 0.5 rad):
ros2 run diffbot_pid_controller pid_controller --ros-args -p target_speed:=0.25 -p target_yaw:=0.5
# Jika ingin remap ke /odom mentah tanpa EKF:
ros2 run diffbot_pid_controller pid_controller --ros-args -r /odometry/filtered:=/odom
```

### Contoh Output yang Diharapkan
```text
Output /cmd_vel konvergen halus mendekati setpoint kecepatan 0.25 m/s dan yaw 0.5 rad tanpa osilasi berlebih.
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

- Jika dt selalu besar atau tidak menentu saat simulasi Gazebo memakai sim time, jalankan node dengan '-p use_sim_time:=true'.
- Jika tidak ada output /cmd_vel, pastikan /odometry/filtered aktif atau lakukan remapping ke /odom.

---

## 6. Hasil Audit & Perbaikan Kode

- Memperbaiki typo parameter 'terget_yaw' -> 'target_yaw' dan topik relatif 'odometry/filtered' -> '/odometry/filtered'.
- Memperbaiki bug kritis 'cur_v = self.target_speed - cur_v' -> 'err_v = self.target_speed - cur_v'.
- Memperbaiki AttributeError 'self.init_v'/'self.init_w' -> 'self.int_v'/'self.int_w'.

---

## 7. Catatan Sim-to-Real

Suku derivatif (kd) pada robot nyata rentan memperkuat noise encoder/IMU; tambahkan low-pass filter pada derivatif error dan perhitungkan deadband PWM motor saat migrasi ke hardware.
