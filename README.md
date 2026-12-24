# ROS 2 Foxy Hybrid-Edge Robotics Portfolio (20 Proyek)

Workspace ROS 2 Foxy Fitzroy (`ros2_ws`) berisi **20 proyek robotika (22 paket)** yang dirancang untuk arsitektur **Hybrid-Edge**: **Jetson Nano 4GB** bertindak sebagai *edge controller/client/monitor* berlatensi rendah, sementara **Docker PC (`root@dimas`)** menanggung beban komputasi & simulasi berat (Gazebo, EKF `robot_localization`, SLAM Toolbox, Nav2, MoveIt 2, fusi pointcloud 3D, dan domain randomization/rosbag replay).

> **Ringkasan Dokumentasi:**
> - Matriks lengkap #1–#20: [docs/PROJECT_MATRIX.md](docs/PROJECT_MATRIX.md)
> - Panduan per proyek (Markdown): `docs/projects/project_01_.../README.md` – `project_20_.../README.md`
> - Panduan per proyek (PDF): `docs/pdf/project_01_....pdf` – `project_20_....pdf` & [docs/pdf/RINGKASAN_20_PROYEK.pdf](docs/pdf/RINGKASAN_20_PROYEK.pdf)

---

## 1. Arsitektur Hybrid-Edge (Jetson Nano vs Docker PC)

### Diagram Mermaid

```mermaid
flowchart LR
    subgraph JN["Jetson Nano 4GB (ARM64 · Ubuntu 20.04.6 · ROS 2 Foxy · RAM ~3.9 GiB)"]
        C1["Core & Reactive Nodes (#1-#5, #7-#11)\nController, Safety, Telemetry, TF2, Wall/DWA/Line/PID/Docking"]
        C2["Edge Clients & Monitors (#6, #12-#16, #20)\nOdomEval, MapMon, PatrolClient, RerouteMon, FusionMon, PickPlace, Readiness"]
        C3["Orchestration & Edge Logic (#17-#19)\nTrajectory Recorder, Fleet Dispatcher, Frontier Rescue"]
    end

    subgraph DDS["Jaringan LAN / Wi-Fi · DDS (ROS_DOMAIN_ID=0)"]
        T1["/scan, /camera/* (SensorDataQoS / BestEffort)"]
        T2["/cmd_vel, /odom, /odometry/filtered, /map, /tf (Reliable)"]
        T3["Action /navigate_to_pose · /arm/* · /fleet/*"]
    end

    subgraph PC["Docker PC (root@dimas · Offload Komputasi Berat)"]
        S1["Gazebo Classic + DiffBot URDF/Xacro + Sensor Plugins"]
        S2["robot_localization EKF · SLAM Toolbox · Nav2 Stack"]
        S3["MoveIt 2 (6-DOF Arm) · Voxel/PointCloud Fusion · Rosbag/Domain Rand"]
    end

    C1 <--> T1
    C1 <--> T2
    C2 <--> T1
    C2 <--> T2
    C2 <--> T3
    C3 <--> T2
    C3 <--> T3
    T1 <--> S1
    T2 <--> S2
    T3 <--> S3
```

### Diagram ASCII (Referensi Terminal)

```text
+--------------------------------------------------+        LAN / DDS (ROS_DOMAIN_ID=0)        +--------------------------------------------------+
|        JETSON NANO 4GB (Edge Client/Monitor)     | <=======================================> |         DOCKER PC (root@dimas - Offload)         |
|  ARM64 | Ubuntu 20.04.6 | ROS 2 Foxy | 3.9 GiB   |                                           |  Gazebo | SLAM Toolbox | Nav2 | MoveIt 2 | EKF   |
+--------------------------------------------------+                                           +--------------------------------------------------+
| * Core (#1-#5): TurtleSim, Safety, CSV, TF2, Lch | -- /cmd_vel, /arm/target_pose ----------> | * Gazebo DiffBot + LiDAR + RGB-D + AprilTag      |
| * Reactive (#7-#11): Wall, DWA, OpenCV, PID, Doc | <-- /scan, /camera/* (SensorDataQoS) ---- | * robot_localization EKF (/odometry/filtered)    |
| * Edge Mon (#6,#12-#16,#20): Eval, SLAM, Nav2,   | <-- /odom, /map, /local_costmap --------- | * SLAM Toolbox (/map, TF map->odom)              |
|   Reroute, Fusion, ArmClient, Readiness          | == /navigate_to_pose (Nav2 Action) =====> | * Nav2 Stack (AMCL, Planner, Controller, BT)     |
| * Logic (#17-#19): TrajRec, Fleet, Frontier SAR  | <-- /tf, /tf_static --------------------> | * MoveIt 2 6-DOF + PointCloud/Voxel + Rosbag     |
+--------------------------------------------------+                                           +--------------------------------------------------+
```

---

## 2. Panduan Setup: Jetson Nano vs Docker PC

### A. Setup di Jetson Nano 4GB (Edge)

```bash
# 1. Source ROS 2 Foxy & pastikan domain ID seragam
source /opt/ros/foxy/setup.bash
export ROS_DOMAIN_ID=0

# 2. Masuk ke workspace & build seluruh 22 paket
cd ~/Documents/ros2_ws
colcon build --symlink-install

# 3. Source overlay workspace
source ~/Documents/ros2_ws/install/setup.bash
```

*(Disarankan menambahkan `export ROS_DOMAIN_ID=0` dan `source ~/Documents/ros2_ws/install/setup.bash` ke `~/.bashrc`.)*

### B. Setup di Docker PC (`root@dimas` — Host Offload)

1. Jalankan container ROS 2 Foxy dengan `--network host` agar multicast DDS dapat saling menemukan dengan Jetson Nano di subnet LAN yang sama:
   ```bash
   docker run -it --rm --network host \
     -e DISPLAY=$DISPLAY \
     -e ROS_DOMAIN_ID=0 \
     -v /tmp/.X11-unix:/tmp/.X11-unix \
     <image_ros2_foxy_gazebo_nav2_moveit2>
   ```
2. Di dalam container Docker PC:
   ```bash
   export ROS_DOMAIN_ID=0
   source /opt/ros/foxy/setup.bash
   # Cek apakah node/topik dari Jetson Nano sudah terlihat:
   ros2 topic list
   ```
3. Jalankan stack simulasi berat di Docker PC sesuai proyek:
   - **Proyek #6–#11**: Gazebo Classic + model `diffbot_description` (`xacro`) + `robot_localization` EKF.
   - **Proyek #12**: `slam_toolbox` (`online_async_launch.py use_sim_time:=true`).
   - **Proyek #13–#14**: Nav2 bringup (`nav2_bringup`) + peta gudang + rintangan dinamis.
   - **Proyek #15**: Gazebo LiDAR + RGB-D Depth Camera + Nav2 VoxelLayer / fusi pointcloud.
   - **Proyek #16–#17**: MoveIt 2 (`move_group`) + simulasi lengan 6-DOF + bridge `/arm/target_pose` & `/arm/replay_pose`.
   - **Proyek #18–#20**: Simulasi 2+ AMR (`/amr_1`, `/amr_2`), SLAM+Nav2 eksplorasi SAR, serta Domain Randomization + `ros2 bag play`.

---

## 3. Alur Build, Verifikasi, & Regenerasi Dokumentasi

### Cek Sintaks Python (`py_compile`) Seluruh Workspace

```bash
cd ~/Documents/ros2_ws
python3 -c "
import glob, py_compile
files = sorted(f for f in glob.glob('src/**/*.py', recursive=True) if '/test/' not in f and '__pycache__' not in f)
for f in files:
    py_compile.compile(f, doraise=True)
print(f'OK: {len(files)} file Python lolos py_compile')
"
```

### Build Seluruh Paket (`colcon`)

```bash
source /opt/ros/foxy/setup.bash
export ROS_DOMAIN_ID=0
colcon build --symlink-install
source install/setup.bash
ros2 pkg list | grep -E '^(turtle_|robot_telemetry|telemetry_|tf2_frame|multi_robot|diffbot_)' | sort
```

### Regenerasi README per Proyek & 21 File PDF

```bash
cd ~/Documents/ros2_ws
python3 scripts/generate_docs_and_pdfs.py
```

---

## 4. Troubleshooting `ROS_DOMAIN_ID=0`, QoS, & Jetson Nano Foxy

| Masalah | Penyebab Umum | Solusi |
|---|---|---|
| Topik antara Jetson Nano & Docker PC tidak saling terlihat | `ROS_DOMAIN_ID` berbeda, container Docker tidak memakai `--network host`, atau firewall memblokir multicast UDP (port 7400+) | Pastikan `export ROS_DOMAIN_ID=0` di kedua mesin, pakai `--network host`, cek `ros2 daemon stop && ros2 daemon start`, dan uji `ros2 multicast receive/send`. |
| Node tidak menerima `/scan` atau `/camera/*` dari Gazebo | **QoS Mismatch**: Gazebo sensor plugins menerbitkan *BestEffort* (`SensorDataQoS`), sedangkan subscriber default `10` meminta *Reliable* | Seluruh subscriber `/scan` dan `/camera/*` di workspace ini (`#7, #8, #9, #15, #20`) sudah diperbarui memakai `rclpy.qos.qos_profile_sensor_data`. Verifikasi dengan `ros2 topic info /scan -v`. |
| `SystemError: initialization of cv_bridge_boost` di Jetson Nano ARM64 | Urutan import `cv_bridge` sebelum `cv2` pada Ubuntu 20.04 ARM64 / OpenCV 4.2 | Selalu lakukan `import cv2` **sebelum** `from cv_bridge import CvBridge` (sudah diterapkan di `diffbot_line_follower`). |
| `Package multi_robot_launch not found` saat `ros2 launch` | Paket tidak mendaftarkan resource ament index di `setup.py` | Sudah diperbaiki pada audit ini; jalankan `colcon build --symlink-install` dan `source install/setup.bash`. |
| `tf2_ros static_transform_publisher` error argumen `--x` | ROS 2 Foxy menggunakan 8 argumen posisional (`x y z yaw pitch roll parent child`), bukan flag `--x` ala Humble | `tf2_frame_tree.launch.py` sudah memakai format posisional Foxy. |
| RAM Jetson Nano penuh / OOM (`3.9 GiB`) | Menjalankan Gazebo, SLAM Toolbox, Nav2, MoveIt 2, atau PointCloud2 penuh langsung di Jetson | Selalu offload proses simulasi/SLAM/Nav2/MoveIt 2 ke Docker PC (`root@dimas`) dan hanya jalankan node edge ringan di Jetson Nano. |

---

## 5. Matriks Status Ringkas (#1 – #20)

Detail topik, parameter, peran, dan perintah lengkap tersedia di [docs/PROJECT_MATRIX.md](docs/PROJECT_MATRIX.md).

| # | Proyek | Paket | Status | README | PDF |
|---:|---|---|---|---|---|
| 01 | TurtleSim Square & Circle Controller | `turtle_square_circle` | `VERIFIED` | [README](docs/projects/project_01_turtlesim_square_circle/README.md) | [PDF](docs/pdf/project_01_turtlesim_square_circle.pdf) |
| 02 | Teleop + Safety Stop | `turtle_teleop_safety` | `VERIFIED` | [README](docs/projects/project_02_teleop_safety_stop/README.md) | [PDF](docs/pdf/project_02_teleop_safety_stop.pdf) |
| 03 | Custom Message Logger & Plotter | `robot_telemetry_interfaces`, `telemetry_logger` | `VERIFIED` | [README](docs/projects/project_03_custom_telemetry_logger/README.md) | [PDF](docs/pdf/project_03_custom_telemetry_logger.pdf) |
| 04 | TF2 Static & Dynamic Frame Tree | `tf2_frame_tree` | `VERIFIED` | [README](docs/projects/project_04_tf2_frame_tree/README.md) | [PDF](docs/pdf/project_04_tf2_frame_tree.pdf) |
| 05 | Launch File Multi-Robot Namespace | `multi_robot_launch` | `VERIFIED` | [README](docs/projects/project_05_multi_robot_launch/README.md) | [PDF](docs/pdf/project_05_multi_robot_launch.pdf) |
| 06 | DiffBot di Gazebo (URDF, Odom, IMU, EKF) | `diffbot_description`, `diffbot_odom_eval` | `STUB/MONITOR` | [README](docs/projects/project_06_diffbot_gazebo_ekf/README.md) | [PDF](docs/pdf/project_06_diffbot_gazebo_ekf.pdf) |
| 07 | Wall Follower (Reactive Navigation) | `diffbot_wall_follower` | `VERIFIED` | [README](docs/projects/project_07_wall_follower/README.md) | [PDF](docs/pdf/project_07_wall_follower.pdf) |
| 08 | Obstacle Avoidance (VFH / DWA-lite) | `diffbot_obstacle_avoidance` | `VERIFIED` | [README](docs/projects/project_08_obstacle_avoidance_dwa_lite/README.md) | [PDF](docs/pdf/project_08_obstacle_avoidance_dwa_lite.pdf) |
| 09 | Line Follower (OpenCV + cv_bridge) | `diffbot_line_follower` | `VERIFIED` | [README](docs/projects/project_09_line_follower_opencv/README.md) | [PDF](docs/pdf/project_09_line_follower_opencv.pdf) |
| 10 | PID Speed & Heading Controller | `diffbot_pid_controller` | `VERIFIED` | [README](docs/projects/project_10_pid_speed_heading/README.md) | [PDF](docs/pdf/project_10_pid_speed_heading.pdf) |
| 11 | Docking / AprilTag Alignment | `diffbot_docking` | `VERIFIED` | [README](docs/projects/project_11_docking_apriltag/README.md) | [PDF](docs/pdf/project_11_docking_apriltag.pdf) |
| 12 | 2D SLAM Mapping (SLAM Toolbox) | `diffbot_slam_helper` | `STUB/MONITOR` | [README](docs/projects/project_12_slam_toolbox_mapping/README.md) | [PDF](docs/pdf/project_12_slam_toolbox_mapping.pdf) |
| 13 | Autonomous Warehouse Navigation (Nav2) | `diffbot_nav2_patrol` | `STUB/MONITOR` | [README](docs/projects/project_13_warehouse_nav2_patrol/README.md) | [PDF](docs/pdf/project_13_warehouse_nav2_patrol.pdf) |
| 14 | Dynamic Obstacle Rerouting | `diffbot_nav2_reroute` | `STUB/MONITOR` | [README](docs/projects/project_14_dynamic_obstacle_rerouting/README.md) | [PDF](docs/pdf/project_14_dynamic_obstacle_rerouting.pdf) |
| 15 | Multi-Sensor Fusion (LiDAR + Depth) | `diffbot_sensor_fusion` | `STUB/MONITOR` | [README](docs/projects/project_15_multi_sensor_fusion/README.md) | [PDF](docs/pdf/project_15_multi_sensor_fusion.pdf) |
| 16 | 6-DOF Robot Arm Pick-and-Place (MoveIt 2) | `diffbot_arm_pick_place` | `STUB/MONITOR` | [README](docs/projects/project_16_arm_pick_place_moveit2/README.md) | [PDF](docs/pdf/project_16_arm_pick_place_moveit2.pdf) |
| 17 | Inverse Kinematics & Trajectory Recorder | `diffbot_arm_trajectory` | `VERIFIED` | [README](docs/projects/project_17_ik_trajectory_recorder/README.md) | [PDF](docs/pdf/project_17_ik_trajectory_recorder.pdf) |
| 18 | Fleet Dispatch Simulator (2+ AMR) | `diffbot_fleet_dispatch` | `VERIFIED` | [README](docs/projects/project_18_fleet_dispatch_amr/README.md) | [PDF](docs/pdf/project_18_fleet_dispatch_amr.pdf) |
| 19 | Search & Rescue + Frontier Exploration | `diffbot_frontier_rescue` | `VERIFIED` | [README](docs/projects/project_19_search_rescue_frontier/README.md) | [PDF](docs/pdf/project_19_search_rescue_frontier.pdf) |
| 20 | Sim-to-Real Pipeline Readiness | `diffbot_sim2real_readiness` | `STUB/MONITOR` | [README](docs/projects/project_20_sim2real_readiness/README.md) | [PDF](docs/pdf/project_20_sim2real_readiness.pdf) |

---

## 6. Keterbatasan yang Diketahui (Known Limitations)

1. **Paket Offload Tidak Terinstal di Jetson Nano**: Berdasarkan audit lingkungan nyata di Jetson Nano, paket `xacro`, `slam_toolbox`, dan `moveit_msgs` tidak terinstal lokal (sengaja untuk menghemat RAM 3,9 GiB). Pengujian penuh proyek `#6`, `#12`, `#13`, `#14`, `#15`, `#16`, dan `#20` membutuhkan Docker PC (`root@dimas`).
2. **URDF Minimal (`diffbot_description`)**: `src/diffbot_description/urdf/diffbot.urdf.xacro` mendefinisikan geometri dasar (`base_link`, roda, `imu_link`), namun belum menyertakan blok `<inertial>` lengkap dan tag plugin `<gazebo>` (diff_drive, IMU, LiDAR, kamera) sehingga simulasi Gazebo di Docker PC memerlukan konfigurasi/overlay plugin Gazebo terpisah.
3. **Verifikasi Tanpa Hardware Fisik**: Seluruh uji verifikasi di repo ini adalah *build check*, `py_compile`, dan *smoke-test* node/callback ROS 2 Foxy di Jetson Nano. Kalibrasi hardware nyata (slip roda, noise LiDAR/IMU, deadband PWM, kalibrasi ekstrinsik kamera) wajib dijalankan sebelum pengoperasian robot fisik.
4. **ROS 2 Foxy Generic Subscription**: Foxy belum mendukung `GenericSubscription` Python secara natif; oleh sebab itu `diffbot_sim2real_readiness` menggunakan pemetaan tipe pesan eksplisit (`LaserScan`, `Twist`, `PoseStamped`, fallback `String`).
