"""Catalog of all 20 ROS 2 Foxy Hybrid-Edge projects in ros2_ws.

All metadata, topics, services, actions, parameters, QoS profiles, bug fixes,
and implementation statuses reflect the actual source code in src/.
"""

PROJECTS = [
    {
        "num": 1,
        "slug": "project_01_turtlesim_square_circle",
        "title": "TurtleSim Square & Circle Controller",
        "level": "Level 1 - Dasar (Core ROS 2)",
        "packages": ["turtle_square_circle"],
        "executables": ["controller"],
        "status": "VERIFIED",
        "status_note": (
            "Paket lolos py_compile, colcon build --symlink-install, dan smoke-test node di Jetson Nano. "
            "File duplikat rusak src/turtle_square_circle/controller.py telah dihapus dan dependensi std_srvs "
            "ditambahkan ke package.xml."
        ),
        "summary": (
            "Kontroler gerak otonom berbasis finite-state machine (fase move dan turn) untuk menggambar "
            "pola persegi 4 sisi serta mode lingkaran pada simulator ringan TurtleSim, lengkap dengan "
            "kontrol warna pena melalui service /turtle1/set_pen."
        ),
        "jetson_role": (
            "Menjalankan node controller (SquareCircleController) dan turtlesim_node secara lokal "
            "(beban CPU/RAM sangat ringan, cocok langsung di Jetson Nano 4GB)."
        ),
        "pc_role": (
            "Opsional: dapat menjalankan turtlesim_node GUI di Docker PC (X11/VNC) sementara node "
            "controller berjalan di Jetson Nano melalui ROS_DOMAIN_ID=0."
        ),
        "nodes": ["square_circle_controller (turtle_square_circle.controller:main)"],
        "topics_pub": [
            ("/turtle1/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Perintah kecepatan linear.x & angular.z pada 20 Hz"),
        ],
        "topics_sub": [
            ("/turtle1/pose", "turtlesim/msg/Pose", "Reliable (depth=10)", "Feedback posisi (x, y, theta) kura-kura untuk kontrol loop tertutup"),
        ],
        "services_actions": [
            ("Client: /turtle1/set_pen", "turtlesim/srv/SetPen", "Mengubah warna & ketebalan garis pena saat mulai dan setelah 2 sisi"),
            ("Client: /clear", "std_srvs/srv/Empty", "Client siap pakai untuk membersihkan kanvas arena"),
        ],
        "params": [
            ("mode", "string", "'square'", "Mode lintasan: 'square' (persegi 4 sisi) atau 'circle' (lingkaran kontinu)"),
        ],
        "tf_frames": "Tidak menggunakan TF2 (koordinat 2D kanvas TurtleSim [0..11] m).",
        "qos_notes": "Menggunakan default Reliable depth=10; cocok dengan turtlesim_node bawaan ROS 2 Foxy.",
        "graph_ascii": (
            "[turtlesim_node] --(/turtle1/pose)--> [square_circle_controller]\n"
            "[square_circle_controller] --(/turtle1/cmd_vel)--> [turtlesim_node]\n"
            "[square_circle_controller] ==(srv: /turtle1/set_pen, /clear)==> [turtlesim_node]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Terminal 1 (Jetson Nano dengan DISPLAY atau Docker PC):",
            "ros2 run turtlesim turtlesim_node",
            "# Terminal 2 (Jetson Nano - mode persegi):",
            "ros2 run turtle_square_circle controller --ros-args -p mode:=square",
            "# Atau mode lingkaran:",
            "ros2 run turtle_square_circle controller --ros-args -p mode:=circle",
            "# Verifikasi topik:",
            "ros2 topic echo /turtle1/cmd_vel --once",
        ],
        "expected_output": (
            "Kura-kura bergerak membentuk persegi 2.0 unit x 2.0 unit dengan perubahan warna pena "
            "setelah sisi ke-2, lalu log mencetak:\n"
            "[INFO] [square_circle_controller]: Pola persegi selesai."
        ),
        "troubleshooting": [
            "Jika muncul error Qt/DISPLAY saat menjalankan turtlesim_node via SSH tanpa monitor, jalankan turtlesim_node di Docker PC (dengan X11/VNC) atau aktifkan Xvfb/X11 forwarding pada ROS_DOMAIN_ID=0.",
            "Jika kura-kura tidak bergerak, pastikan /turtle1/pose terpublikasi dengan 'ros2 topic hz /turtle1/pose'.",
        ],
        "audit_fixes": [
            "Menghapus file duplikat rusak src/turtle_square_circle/controller.py yang gagal py_compile.",
            "Menambahkan <depend>std_srvs</depend> dan melengkapi metadata package.xml serta setup.py.",
        ],
        "sim2real_notes": (
            "Pola state-machine move/turn berbasis odometri ini menjadi fondasi gerak open/closed-loop "
            "pada robot nyata; di robot fisik diperlukan toleransi slip roda dan akselerasi trapezoidal "
            "agar tidak terjadi overshoot sudut 90 derajat."
        ),
    },
    {
        "num": 2,
        "slug": "project_02_teleop_safety_stop",
        "title": "Teleop + Safety Stop Filter",
        "level": "Level 1 - Dasar (Core ROS 2)",
        "packages": ["turtle_teleop_safety"],
        "executables": ["safety_filter"],
        "status": "VERIFIED",
        "status_note": (
            "Bug kritis indentasi publish_safe_cmd(), typo node 'sefety_filter', dan typo 'rclpy.shutdwon()' "
            "telah diperbaiki. Lolos py_compile, colcon build, dan smoke-test node di Jetson Nano."
        ),
        "summary": (
            "Node filter keselamatan (command multiplexer/guard) yang membatasi kecepatan linear/angular "
            "dari teleop (/teleop_cmd_vel) dan menghentikan gerak maju otomatis ketika posisi robot mendekati "
            "batas aman arena [min_bound, max_bound]."
        ),
        "jetson_role": (
            "Menjalankan safety_filter dan teleop keyboard secara lokal sebagai lapisan proteksi "
            "edge real-time berlatensi rendah (20 Hz)."
        ),
        "pc_role": (
            "Opsional: menjalankan turtlesim_node (GUI) atau simulator Gazebo pengganti di Docker PC "
            "dengan ROS_DOMAIN_ID=0."
        ),
        "nodes": ["safety_filter (turtle_teleop_safety.safety_filter:main)"],
        "topics_pub": [
            ("/turtle1/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Perintah kecepatan aman hasil clamping & boundary guard (20 Hz)"),
        ],
        "topics_sub": [
            ("/teleop_cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Input perintah teleop mentah dari operator"),
            ("/turtle1/pose", "turtlesim/msg/Pose", "Reliable (depth=10)", "Pose aktual untuk pengecekan zona batas arena"),
        ],
        "services_actions": [
            ("-", "-", "Tidak menggunakan service/action; murni pipeline pub-sub deterministik"),
        ],
        "params": [
            ("max_linear_speed", "double", "2.0", "Batas kecepatan linear maksimum (m/s atau unit/s)"),
            ("max_angular_speed", "double", "2.0", "Batas kecepatan sudut maksimum (rad/s)"),
            ("min_bound", "double", "1.2", "Batas bawah zona aman sumbu X/Y"),
            ("max_bound", "double", "9.8", "Batas atas zona aman sumbu X/Y"),
        ],
        "tf_frames": "Tidak menggunakan TF2 (monitoring batas berbasis Pose 2D).",
        "qos_notes": "Default Reliable depth=10. Pastikan remapping teleop menuju /teleop_cmd_vel agar tidak bentrok langsung dengan /turtle1/cmd_vel.",
        "graph_ascii": (
            "[teleop_key] --(/teleop_cmd_vel)--> [safety_filter] --(/turtle1/cmd_vel)--> [turtlesim_node]\n"
            "[turtlesim_node] --(/turtle1/pose)--> [safety_filter]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Terminal 1: Simulator",
            "ros2 run turtlesim turtlesim_node",
            "# Terminal 2: Safety Filter",
            "ros2 run turtle_teleop_safety safety_filter",
            "# Terminal 3: Teleop dengan remapping ke /teleop_cmd_vel",
            "ros2 run turtlesim turtle_teleop_key --ros-args -r /turtle1/cmd_vel:=/teleop_cmd_vel",
        ],
        "expected_output": (
            "Saat robot mendekati dinding (x <= 1.2 atau x >= 9.8 atau y <= 1.2 atau y >= 9.8) sambil "
            "diberi perintah maju, linear.x dipaksa menjadi 0.0 dan muncul log:\n"
            "[WARN] [safety_filter]: SAFETY STOP aktif di pose (9.81, 5.54)"
        ),
        "troubleshooting": [
            "Jika robot menabrak dinding tanpa terhenti, cek dengan 'ros2 topic info /turtle1/cmd_vel' apakah teleop langsung menerbitkan ke /turtle1/cmd_vel (lupa remap).",
            "Jika robot tidak bergerak sama sekali, pastikan /turtle1/pose sudah aktif karena filter menahan output (0,0) sebelum pose pertama diterima.",
        ],
        "audit_fixes": [
            "Memperbaiki bug indentasi kritis di publish_safe_cmd() sehingga output aman selalu dipublikasikan baik di zona normal maupun zona batas.",
            "Memperbaiki typo nama node ('sefety_filter' -> 'safety_filter'), topik relatif ('turtle1/cmd_vel' -> '/turtle1/cmd_vel'), dan 'rclpy.shutdwon()' -> 'rclpy.shutdown()'.",
        ],
        "sim2real_notes": (
            "Pola safety filter (mux/guard) ini identik dengan twist_mux atau collision monitor pada AMR nyata; "
            "pada hardware fisik perlu ditambahkan watchdog timeout (misal 0.5 detik tanpa perintah -> stop) "
            "serta emergency stop berbasis bumper/LiDAR."
        ),
    },
    {
        "num": 3,
        "slug": "project_03_custom_telemetry_logger",
        "title": "Custom Message Logger & Plotter (.msg/.srv, CSV/rosbag)",
        "level": "Level 1 - Dasar (Core ROS 2)",
        "packages": ["robot_telemetry_interfaces", "telemetry_logger"],
        "executables": ["telemetry_publisher", "telemetry_logger"],
        "status": "VERIFIED",
        "status_note": (
            "Bug kritis typo field 'bool succes' -> 'bool success' pada ResetLogger.srv telah diperbaiki "
            "dan dibangun ulang dengan colcon. Verifikasi pub-sub, penulisan CSV, dan service /reset_telemetry_log "
            "berjalan bersih di Jetson Nano."
        ),
        "summary": (
            "Mendefinisikan antarmuka ROS 2 kustom Telemetry.msg dan ResetLogger.srv (paket CMake rosidl), "
            "dilengkapi publisher telemetri simulasi baterai/suhu/kecepatan dan node logger CSV dengan "
            "layanan reset log daring serta dukungan perekaman rosbag2."
        ),
        "jetson_role": (
            "Menjalankan telemetry_publisher dan telemetry_logger secara penuh di Jetson Nano, menulis CSV "
            "ke disk lokal dan melayani service /reset_telemetry_log."
        ),
        "pc_role": (
            "Opsional: analisis plotting offline (PlotJuggler / matplotlib / ros2 bag play) dari file CSV "
            "atau direktori rosbag2."
        ),
        "nodes": [
            "telemetry_publisher (telemetry_logger.telemetry_publisher:main)",
            "telemetry_logger (telemetry_logger.logger_node:main)",
        ],
        "topics_pub": [
            ("/robot_telemetry", "robot_telemetry_interfaces/msg/Telemetry", "Reliable (depth=10)", "Stream telemetri 2 Hz (stamp, robot_id, battery_voltage, motor_temp_c, linear_speed)"),
        ],
        "topics_sub": [
            ("/robot_telemetry", "robot_telemetry_interfaces/msg/Telemetry", "Reliable (depth=10)", "Dicatat ke file CSV pada setiap pesan masuk"),
        ],
        "services_actions": [
            ("Server: /reset_telemetry_log", "robot_telemetry_interfaces/srv/ResetLogger", "Mengosongkan ulang file CSV bila clear_csv=true"),
        ],
        "params": [
            ("csv_path", "string", "'/home/jetson/Documents/ros2_ws/telemetry_log.csv'", "Lokasi output file CSV telemetri"),
        ],
        "tf_frames": "Tidak menggunakan TF2.",
        "qos_notes": "Reliable depth=10 agar tidak ada sampel telemetri yang hilang saat logging ke CSV maupun rosbag2.",
        "graph_ascii": (
            "[telemetry_publisher] --(/robot_telemetry)--> [telemetry_logger] --> (telemetry_log.csv)\n"
            "[ros2 service call] ==(/reset_telemetry_log)==> [telemetry_logger]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Verifikasi definisi interface:",
            "ros2 interface show robot_telemetry_interfaces/msg/Telemetry",
            "ros2 interface show robot_telemetry_interfaces/srv/ResetLogger",
            "# Terminal 1: Publisher telemetri",
            "ros2 run telemetry_logger telemetry_publisher",
            "# Terminal 2: Logger CSV",
            "ros2 run telemetry_logger telemetry_logger --ros-args -p csv_path:=/tmp/telemetry_log.csv",
            "# Terminal 3: Uji service reset CSV & rekam rosbag2",
            "ros2 service call /reset_telemetry_log robot_telemetry_interfaces/srv/ResetLogger \"{clear_csv: true}\"",
            "ros2 bag record /robot_telemetry -o /tmp/telemetry_bag",
        ],
        "expected_output": (
            "File CSV terisi baris dengan header:\n"
            "sec,nanosec,robot_id,battery_voltage,motor_temp_c,linear_speed\n"
            "Service call mengembalikan: response.success=True, message='CSV di-reset: /tmp/telemetry_log.csv'"
        ),
        "troubleshooting": [
            "Jika muncul ModuleNotFoundError untuk robot_telemetry_interfaces, pastikan 'colcon build --symlink-install' sukses dan jalankan 'source install/setup.bash'.",
            "Setelah mengubah .msg/.srv, selalu rebuild paket interface agar binding Python rosidl diperbarui.",
        ],
        "audit_fixes": [
            "Memperbaiki typo kritis di ResetLogger.srv: 'bool succes' -> 'bool success' agar cocok dengan logger_node.py.",
            "Membersihkan dependensi tidak terpakai (std_srvs) dan memperbarui metadata package.xml/setup.py.",
        ],
        "sim2real_notes": (
            "Pada robot nyata, mengganti sumber angka dummy di telemetry_publisher dengan pembacaan ADC baterai "
            "dan sensor suhu motor (I2C/CAN) menjaga kontrak pesan Telemetry.msg tetap identik tanpa mengubah "
            "pipeline logger maupun plotter."
        ),
    },
    {
        "num": 4,
        "slug": "project_04_tf2_frame_tree",
        "title": "TF2 Static & Dynamic Frame Tree",
        "level": "Level 1 - Dasar (Core ROS 2)",
        "packages": ["tf2_frame_tree"],
        "executables": ["odom_broadcaster"],
        "status": "VERIFIED",
        "status_note": (
            "Node odom_broadcaster terverifikasi dan telah dilengkapi launch file tf2_frame_tree.launch.py "
            "yang menayangkan transform statis base_link -> lidar_link dan base_link -> camera_link (sintaks Foxy)."
        ),
        "summary": (
            "Membangun pohon transformasi koordinat TF2 lengkap: transform dinamis odom -> base_link pada 20 Hz "
            "(lintasan melingkar radius 1.5 m) serta transform statis base_link -> lidar_link dan base_link -> camera_link."
        ),
        "jetson_role": (
            "Menjalankan odom_broadcaster dan static_transform_publisher melalui launch file secara lokal "
            "di Jetson Nano untuk memverifikasi rantai TF2 lintas node."
        ),
        "pc_role": (
            "Opsional: visualisasi pohon TF 3D menggunakan RViz2 di Docker PC (ROS_DOMAIN_ID=0) atau "
            "menghasilkan diagram PDF dengan tf2_tools view_frames.py."
        ),
        "nodes": [
            "odom_broadcaster (tf2_frame_tree.odom_broadcaster:main)",
            "base_to_lidar_tf (tf2_ros static_transform_publisher)",
            "base_to_camera_tf (tf2_ros static_transform_publisher)",
        ],
        "topics_pub": [
            ("/tf", "tf2_msgs/msg/TFMessage", "Reliable / Volatile", "Transform dinamis odom -> base_link (20 Hz)"),
            ("/tf_static", "tf2_msgs/msg/TFMessage", "Reliable / TransientLocal", "Transform statis base_link -> lidar_link & camera_link"),
        ],
        "topics_sub": [],
        "services_actions": [
            ("-", "-", "Transformasi dikonsumsi via tf2_ros Buffer/TransformListener"),
        ],
        "params": [
            ("launch static args", "positional (Foxy)", "lidar:(0.10,0,0.18), camera:(0.18,0,0.12)", "Offset pemasangan sensor terhadap base_link"),
        ],
        "tf_frames": "odom --(dinamis 20Hz)--> base_link --(statis)--> lidar_link & camera_link",
        "qos_notes": "/tf memakai Volatile sedangkan /tf_static wajib TransientLocal agar subscriber yang menyala belakangan tetap menerima transform statis.",
        "graph_ascii": (
            "          [odom]\n"
            "            |  (dinamis 20 Hz via odom_broadcaster)\n"
            "            v\n"
            "       [base_link]\n"
            "       /         \\\n"
            " (statis)       (statis)\n"
            "     v             v\n"
            "[lidar_link]  [camera_link]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan seluruh TF tree (dinamis + statis):",
            "ros2 launch tf2_frame_tree tf2_frame_tree.launch.py",
            "# Terminal 2: Verifikasi transform odom -> lidar_link:",
            "ros2 run tf2_ros tf2_echo odom lidar_link",
            "# Verifikasi transform base_link -> camera_link:",
            "ros2 run tf2_ros tf2_echo base_link camera_link",
        ],
        "expected_output": (
            "tf2_echo odom lidar_link menampilkan translasi dinamis (berubah halus mengikuti lintasan melingkar "
            "berradius ~1.5 m + offset lidar z=0.18 m) dan rotasi quaternion yang valid."
        ),
        "troubleshooting": [
            "Di ROS 2 Foxy, static_transform_publisher menggunakan 8 argumen posisional (x y z yaw pitch roll parent child), bukan flag --x/--y seperti ROS 2 Humble.",
            "Jika muncul error 'Could not find a connection between odom and lidar_link', pastikan clock kedua host tersinkronisasi (NTP/chrony) dan ROS_DOMAIN_ID=0 sama.",
        ],
        "audit_fixes": [
            "Menambahkan launch/tf2_frame_tree.launch.py untuk melengkapi static TF lidar_link dan camera_link.",
            "Memperbarui setup.py agar menginstal direktori launch/ serta menambah exec_depend launch & launch_ros di package.xml.",
        ],
        "sim2real_notes": (
            "Kesalahan kecil pada tanda/offset transform base_link -> lidar_link atau camera_link akan menyebabkan "
            "peta SLAM berputar atau proyeksi obstacle meleset di Nav2. Selalu ukur offset fisik dengan akurasi milimeter."
        ),
    },
    {
        "num": 5,
        "slug": "project_05_multi_robot_launch",
        "title": "Launch File Multi-Robot Namespace",
        "level": "Level 1 - Dasar (Core ROS 2)",
        "packages": ["multi_robot_launch"],
        "executables": ["(launch) multi_turtle.launch.py"],
        "status": "VERIFIED",
        "status_note": (
            "Bug kritis setup.py yang tidak mendaftarkan resource ament index dan package.xml telah diperbaiki "
            "sehingga 'ros2 launch multi_robot_launch multi_turtle.launch.py' dapat ditemukan dan dieksekusi."
        ),
        "summary": (
            "Menjalankan beberapa instansi robot dalam satu file launch Python dengan isolasi namespace "
            "(/bot_a dan /bot_b), remapping topik terpisah, serta injeksi variabel lingkungan ROS_DOMAIN_ID."
        ),
        "jetson_role": (
            "Menjalankan launch file multi-robot atau mengirim perintah kontrol terpisah ke /bot_a/turtle1/cmd_vel "
            "dan /bot_b/turtle1/cmd_vel."
        ),
        "pc_role": (
            "Opsional: menjalankan jendela GUI multi-turtlesim di Docker PC (X11/VNC) sambil dikendalikan "
            "dari Jetson Nano."
        ),
        "nodes": [
            "/bot_a/sim (turtlesim/turtlesim_node)",
            "/bot_b/sim (turtlesim/turtlesim_node)",
        ],
        "topics_pub": [
            ("/bot_a/turtle1/pose", "turtlesim/msg/Pose", "Reliable (depth=10)", "Pose robot A terisolasi dalam namespace /bot_a"),
            ("/bot_b/turtle1/pose", "turtlesim/msg/Pose", "Reliable (depth=10)", "Pose robot B terisolasi dalam namespace /bot_b"),
        ],
        "topics_sub": [
            ("/bot_a/turtle1/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Kontrol kecepatan khusus robot A"),
            ("/bot_b/turtle1/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Kontrol kecepatan khusus robot B"),
        ],
        "services_actions": [
            ("Server: /bot_a/spawn, /bot_b/spawn", "turtlesim/srv/Spawn", "Service bawaan terisolasi per namespace"),
        ],
        "params": [
            ("ros_domain_id", "launch argument", "env ROS_DOMAIN_ID (default '0')", "Mengatur ROS_DOMAIN_ID via SetEnvironmentVariable"),
        ],
        "tf_frames": "Tidak menggunakan TF2; pola namespace ini menjadi dasar multi-AMR dengan TF prefix.",
        "qos_notes": "Default Reliable depth=10. Isolasi namespace mencegah tabrakan topik /cmd_vel antar robot pada domain DDS yang sama.",
        "graph_ascii": (
            "[multi_turtle.launch.py (ROS_DOMAIN_ID=0)]\n"
            "  |-- namespace /bot_a --> /bot_a/sim (/bot_a/turtle1/cmd_vel, /bot_a/turtle1/pose)\n"
            "  |-- namespace /bot_b --> /bot_b/sim (/bot_b/turtle1/cmd_vel, /bot_b/turtle1/pose)"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan launch file multi-robot:",
            "ros2 launch multi_robot_launch multi_turtle.launch.py ros_domain_id:=0",
            "# Verifikasi isolasi node & topik:",
            "ros2 node list",
            "ros2 topic list | grep -E 'bot_a|bot_b'",
            "# Gerakkan bot_a saja tanpa mengganggu bot_b:",
            "ros2 topic pub --once /bot_a/turtle1/cmd_vel geometry_msgs/msg/Twist '{linear: {x: 1.5}}'",
        ],
        "expected_output": (
            "ros2 node list menampilkan /bot_a/sim dan /bot_b/sim secara terpisah; "
            "perintah ke /bot_a/turtle1/cmd_vel hanya menggerakkan robot A."
        ),
        "troubleshooting": [
            "Jika muncul 'Package multi_robot_launch not found', pastikan sudah menjalankan colcon build setelah perbaikan setup.py dan source install/setup.bash.",
            "Di mode headless SSH tanpa X11, jalankan launch di Docker PC atau gunakan xvfb-run untuk pengujian otomatis.",
        ],
        "audit_fixes": [
            "Menambahkan data_files ament resource index dan package.xml pada setup.py (sebelumnya paket tidak terdeteksi ros2 launch).",
            "Mengaktifkan SetEnvironmentVariable('ROS_DOMAIN_ID', domain_id) pada multi_turtle.launch.py dan menambah exec_depend launch/launch_ros.",
        ],
        "sim2real_notes": (
            "Pola namespace + launch argument ini langsung dipakai saat mengoperasikan armada 2+ AMR nyata "
            "(Proyek #18), ditambah konfigurasi frame_prefix TF2 agar frame odom/base_link antar robot tidak bentrok."
        ),
    },
    {
        "num": 6,
        "slug": "project_06_diffbot_gazebo_ekf",
        "title": "Differential Drive Robot di Gazebo (URDF/Xacro, Odom, IMU, EKF)",
        "level": "Level 2 - Menengah (Simulasi & Sensor)",
        "packages": ["diffbot_description", "diffbot_odom_eval"],
        "executables": ["odom_ekf_compare"],
        "status": "STUB/MONITOR",
        "status_note": (
            "URDF/Xacro diffbot.urdf.xacro (dipasang via CMakeLists.txt) dan node evaluasi odom_ekf_compare "
            "telah diperbaiki dan lolos build/py_compile di Jetson Nano. Simulasi Gazebo, xacro expansion, "
            "dan robot_localization EKF di-offload ke Docker PC (root@dimas)."
        ),
        "summary": (
            "Model robot differential-drive (diffbot) berbasis URDF/Xacro dengan roda kiri/kanan dan frame IMU, "
            "dipasangkan dengan node evaluator edge (odom_ekf_compare) untuk mengukur divergensi Euclidean antara "
            "wheel odometry mentah (/odom) dan estimasi EKF (/odometry/filtered)."
        ),
        "jetson_role": (
            "Menyimpan deskripsi URDF/Xacro dan menjalankan node monitor ringan odom_ekf_compare untuk "
            "memantau selisih drift raw odom vs EKF secara real-time."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo Classic, memproses xacro -> URDF, robot_state_publisher, "
            "plugin diff_drive + IMU, serta node ekf_node (robot_localization) yang menerbitkan /odometry/filtered."
        ),
        "nodes": [
            "odom_ekf_compare (diffbot_odom_eval.odom_ekf_compare:main) [Jetson Nano]",
            "gazebo / robot_state_publisher / ekf_filter_node [Docker PC offload]",
        ],
        "topics_pub": [
            ("(log stdout)", "ROS 2 Logger INFO", "-", "Laporan periodik 1 Hz: raw=(x,y) ekf=(x,y) diff=d.dddm"),
        ],
        "topics_sub": [
            ("/odom", "nav_msgs/msg/Odometry", "Reliable (depth=10)", "Wheel odometry mentah dari Gazebo diff_drive"),
            ("/odometry/filtered", "nav_msgs/msg/Odometry", "Reliable (depth=10)", "Odometry terfusi IMU+wheel dari EKF robot_localization"),
        ],
        "services_actions": [
            ("-", "-", "Monitoring pasif; tidak memanggil service"),
        ],
        "params": [
            ("URDF properties", "xacro", "wheel_radius=0.065m, wheel_sep=0.28m", "Geometri dasar diffbot pada diffbot.urdf.xacro"),
        ],
        "tf_frames": "odom -> base_link -> {left_wheel_link, right_wheel_link, imu_link}",
        "qos_notes": "Reliable depth=10 pada /odom dan /odometry/filtered. Pastikan use_sim_time konsisten bila membandingkan timestamp dengan rosbag.",
        "graph_ascii": (
            "[Docker PC: Gazebo DiffBot + EKF]\n"
            "  |--(/odom)--------------> [Jetson: odom_ekf_compare]\n"
            "  |--(/odometry/filtered)-> [Jetson: odom_ekf_compare] --> Log drift (m)"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# [Docker PC root@dimas] Jalankan Gazebo + DiffBot + robot_localization EKF",
            "# [Jetson Nano] Jalankan evaluator perbandingan odom vs EKF:",
            "ros2 run diffbot_odom_eval odom_ekf_compare",
            "# Verifikasi file URDF terinstal di install/share:",
            "ls -la $(ros2 pkg prefix diffbot_description)/share/diffbot_description/urdf/",
        ],
        "expected_output": (
            "[INFO] [odom_ekf_compare]: raw=(1.24,0.08) ekf=(1.21,0.05) diff=0.042m"
        ),
        "troubleshooting": [
            "Paket xacro tidak terinstal di Jetson Nano (terkonfirmasi saat audit); proses konversi xacro ke URDF dilakukan di Docker PC.",
            "Jika odom_ekf_compare diam tidak mencetak log, periksa apakah /odom DAN /odometry/filtered sama-sama aktif dengan 'ros2 topic list'.",
        ],
        "audit_fixes": [
            "Memperbaiki 3 bug di odom_ekf_compare.py: SyntaxError kurang tanda kurung tutup, NameError 'odometry' -> 'Odometry', dan AttributeError 'self.ekf_odomx' -> 'self.ekf_odom.x', serta menormalkan topik '/odometry/filtered'.",
            "Menambahkan install(DIRECTORY urdf ...) pada diffbot_description/CMakeLists.txt agar URDF ikut terinstal.",
        ],
        "sim2real_notes": (
            "URDF saat ini belum menyertakan tag <inertial> dan plugin Gazebo <gazebo> secara eksplisit; "
            "di Docker PC/hardware pastikan matriks inersia, kovariansi IMU, dan kalibrasi radius/jarak roda "
            "disetel akurat agar EKF tidak mengalami divergensi."
        ),
    },
    {
        "num": 7,
        "slug": "project_07_wall_follower",
        "title": "Wall Follower (Reactive Navigation)",
        "level": "Level 2 - Menengah (Navigasi Reaktif)",
        "packages": ["diffbot_wall_follower"],
        "executables": ["wall_follower"],
        "status": "VERIFIED",
        "status_note": (
            "6 bug kritis di wall_follower_node.py (import LeserScan, typo terget_dist, early return di loop _sector_min, "
            "clamping min(-.9), WallfollowerNode, nope.pub) telah diperbaiki dan QoS disesuaikan ke SensorDataQoS. "
            "Lolos py_compile, colcon build, dan smoke-test LaserScan -> /cmd_vel di Jetson Nano."
        ),
        "summary": (
            "Kontroler navigasi reaktif pengikut dinding kanan (right-hand wall follower) berbasis data "
            "LaserScan 2D: memantau sektor depan (-20..+20 deg) untuk menghindari tabrakan dan sektor kanan "
            "(-110..-50 deg) dengan kontrol proporsional untuk menjaga jarak target_dist."
        ),
        "jetson_role": (
            "Menjalankan node wall_follower secara real-time di Jetson Nano (komputasi O(N) sangat ringan "
            "pada array LaserScan)."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan simulasi Gazebo dunia koridor/labirin dan mempublikasikan "
            "sensor LiDAR /scan serta menerima /cmd_vel."
        ),
        "nodes": ["wall_follower_node (diffbot_wall_follower.wall_follower_node:main)"],
        "topics_pub": [
            ("/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Perintah kecepatan linear.x & angular.z hasil kontrol reaktif"),
        ],
        "topics_sub": [
            ("/scan", "sensor_msgs/msg/LaserScan", "SensorDataQoS (BestEffort)", "Data jarak LiDAR 2D dari Gazebo atau LiDAR fisik"),
        ],
        "services_actions": [
            ("-", "-", "Kontroler reaktif murni tanpa service/action"),
        ],
        "params": [
            ("target_dist", "double", "0.6", "Jarak ideal terhadap dinding kanan (meter)"),
        ],
        "tf_frames": "Mengasumsikan LaserScan sejajar orientasi maju base_link (0 deg = depan, -90 deg = kanan).",
        "qos_notes": "Subscribing /scan menggunakan qos_profile_sensor_data (BestEffort) agar kompatibel dengan publisher Gazebo ray_sensor (BestEffort) maupun driver LiDAR Reliable.",
        "graph_ascii": (
            "[Docker PC Gazebo / LiDAR] --(/scan, SensorDataQoS)--> [Jetson: wall_follower_node]\n"
            "[Jetson: wall_follower_node] --(/cmd_vel, Reliable)--> [Docker PC Gazebo / Base]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan node wall follower di Jetson Nano:",
            "ros2 run diffbot_wall_follower wall_follower --ros-args -p target_dist:=0.6",
            "# Cek output /cmd_vel saat /scan aktif:",
            "ros2 topic echo /cmd_vel",
        ],
        "expected_output": (
            "Jika rintangan depan < 0.55 m: linear.x=0.05, angular.z=0.8 (belok kiri menjauh).\n"
            "Jika depan aman: linear.x=0.22, angular.z=clamp(1.2 * (target_dist - right), -0.8, 0.8)."
        ),
        "troubleshooting": [
            "Jika node tidak menerima /scan dari Gazebo, cek QoS publisher dengan 'ros2 topic info /scan -v' (node ini sudah memakai SensorDataQoS agar kompatibel).",
            "Jika robot berbelok ke arah berlawanan, periksa konvensi sudut angle_min/angle_max pada driver LiDAR (beberapa LiDAR memakai rentang 0..2pi alih-alih -pi..+pi).",
        ],
        "audit_fixes": [
            "Memperbaiki import LeserScan -> LaserScan dan typo parameter terget_dist -> target_dist.",
            "Memperbaiki bug logika kritis: unindent 'return min(vals)' yang sebelumnya keluar pada iterasi pertama loop.",
            "Memperbaiki clamping angular 'min(-.9, ...)' -> 'min(0.8, ...)', typo kelas WallfollowerNode, typo 'nope.pub', dan mengganti QoS /scan ke qos_profile_sensor_data.",
        ],
        "sim2real_notes": (
            "Pada LiDAR nyata (seperti RPLiDAR A1/A2), noise titik tunggal dapat memicu belokan mendadak; "
            "pertimbangkan filter median atau persentil ke-10 pada tiap sektor sebelum masuk kontroler P/PD."
        ),
    },
    {
        "num": 8,
        "slug": "project_08_obstacle_avoidance_dwa_lite",
        "title": "Obstacle Avoidance (VFH / DWA-lite)",
        "level": "Level 2 - Menengah (Navigasi Reaktif)",
        "packages": ["diffbot_obstacle_avoidance"],
        "executables": ["dwa_lite_avoidance"],
        "status": "VERIFIED",
        "status_note": (
            "9 bug sintaks dan logika pada dwa_lite_avoidance.py telah diperbaiki sepenuhnya. "
            "Lolos py_compile, colcon build, dan smoke-test pemrosesan LaserScan -> /cmd_vel di Jetson Nano."
        ),
        "summary": (
            "Algoritma penghindaran rintangan reaktif DWA-lite yang mengevaluasi N kandidat kecepatan sudut "
            "(w dalam [-1.2, +1.2] rad/s) berdasarkan fungsi skor clearance sektor, penalti perubahan heading, "
            "dan penalti tabrakan keras di bawah safe_dist."
        ),
        "jetson_role": (
            "Menjalankan dwa_lite_avoidance secara real-time di Jetson Nano untuk memilih trajektori sudut "
            "optimal tanpa membebani RAM."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan lingkungan simulasi Gazebo dengan rintangan statis/acak "
            "serta menyuplai /scan."
        ),
        "nodes": ["dwa_lite_avoidance (diffbot_obstacle_avoidance.dwa_lite_avoidance:main)"],
        "topics_pub": [
            ("/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Kandidat kecepatan terbaik (linear.x & angular.z)"),
        ],
        "topics_sub": [
            ("/scan", "sensor_msgs/msg/LaserScan", "SensorDataQoS (BestEffort)", "Data LiDAR 2D untuk evaluasi clearance multi-sektor"),
        ],
        "services_actions": [
            ("-", "-", "Evaluasi reaktif tiap callback LaserScan"),
        ],
        "params": [
            ("desired_speed", "double", "0.28", "Kecepatan linear nominal saat ruang depan >= safe_dist (m/s)"),
            ("safe_dist", "double", "0.65", "Jarak aman minimum sebelum penalti tabrakan -10.0 aktif (m)"),
            ("num_candidates", "integer", "15", "Jumlah kandidat kecepatan sudut w yang disampel"),
        ],
        "tf_frames": "Mengasumsikan frame LaserScan sejajar sumbu maju base_link.",
        "qos_notes": "Subscribing /scan memakai qos_profile_sensor_data (BestEffort); publishing /cmd_vel memakai Reliable depth=10.",
        "graph_ascii": (
            "[Docker PC Gazebo / LiDAR] --(/scan, SensorDataQoS)--> [Jetson: dwa_lite_avoidance]\n"
            "[Jetson: dwa_lite_avoidance] --(/cmd_vel, Reliable)--> [Docker PC Gazebo / Base]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan penghindaran rintangan DWA-lite:",
            "ros2 run diffbot_obstacle_avoidance dwa_lite_avoidance --ros-args -p safe_dist:=0.65 -p num_candidates:=15",
            "# Pantau perintah kecepatan terpilih:",
            "ros2 topic echo /cmd_vel",
        ],
        "expected_output": (
            "Saat depan bebas (>= 0.65 m), linear.x=0.28 m/s dan angular.z mengarah ke celah dengan clearance "
            "terbesar dan penalti belok terkecil; saat terhalang (< 0.65 m), linear.x melambat ke 0.06 m/s."
        ),
        "troubleshooting": [
            "Jika robot terus berputar di tempat pada ruang sempit, turunkan safe_dist (misal 0.45 m) atau naikkan num_candidates menjadi 21.",
            "Pastikan tidak ada node lain (seperti wall_follower atau teleop) yang bersamaan menulis ke /cmd_vel.",
        ],
        "audit_fixes": [
            "Memperbaiki IndentationError di loop kandidat, SyntaxError 'def main(args=None)' tanpa titik dua, dan typo 'front_min -' -> 'front_min ='.",
            "Memperbaiki safe_dist membaca integer_value -> double_value, typo LaserSacn/LasserScan/scan_sc/vlas/pubish.",
            "Memperbaiki pembuatan self.pub (sebelumnya salah menimpa self.sub dengan create_subscription Twist) dan menerapkan qos_profile_sensor_data.",
        ],
        "sim2real_notes": (
            "DWA-lite tidak mempertimbangkan dinamika akselerasi dan footprint persegi panjang robot secara penuh; "
            "untuk deployment nyata tambahkan inflation radius sebesar setengah lebar robot + margin pengereman."
        ),
    },
    {
        "num": 9,
        "slug": "project_09_line_follower_opencv",
        "title": "Line Follower (OpenCV + cv_bridge)",
        "level": "Level 2 - Menengah (Computer Vision)",
        "packages": ["diffbot_line_follower"],
        "executables": ["line_follower"],
        "status": "VERIFIED",
        "status_note": (
            "4 bug kritis (self.sub menimpa publisher, slice 'o:w', cv2COLOR_BRG2GRAY, typo 'maks') telah diperbaiki "
            "dan QoS kamera disesuaikan ke SensorDataQoS. Terverifikasi dengan OpenCV + cv_bridge asli di Jetson Nano."
        ),
        "summary": (
            "Node visi komputer pengikut garis gelap menggunakan OpenCV dan cv_bridge: mengambil Region of Interest "
            "(35% bagian bawah citra), konversi grayscale, thresholding biner terbalik, perhitungan centroid momen "
            "piksel (cx), dan kontrol proporsional kemudi."
        ),
        "jetson_role": (
            "Menjalankan line_follower secara lokal di Jetson Nano (OpenCV 4 + cv_bridge tersedia natif); "
            "beban CPU rendah karena hanya memproses ROI 35% bawah."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo dengan kamera depan/bawah pada lintasan garis "
            "dan mempublikasikan /camera/image_raw."
        ),
        "nodes": ["line_follower_node (diffbot_line_follower.line_follower_node:main)"],
        "topics_pub": [
            ("/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Perintah linear.x & angular.z hasil pelacakan centroid garis"),
        ],
        "topics_sub": [
            ("/camera/image_raw", "sensor_msgs/msg/Image", "SensorDataQoS (BestEffort)", "Citra RGB/BGR dari kamera simulasi atau kamera CSI/USB"),
        ],
        "services_actions": [
            ("-", "-", "Pipeline visi komputer streaming tanpa service"),
        ],
        "params": [
            ("image_topic", "string", "'/camera/image_raw'", "Topik citra input kamera"),
            ("linear_speed", "double", "0.18", "Kecepatan maju saat garis terdeteksi (m/s)"),
            ("kp_steer", "double", "0.004", "Gain proporsional error piksel horizontal ke rad/s"),
        ],
        "tf_frames": "Tidak menggunakan TF2 (kontrol langsung di ruang citra 2D / image-based visual servoing).",
        "qos_notes": "Subscribing citra kamera memakai qos_profile_sensor_data agar tidak menumpuk frame lama di jaringan Wi-Fi antara Docker PC dan Jetson Nano.",
        "graph_ascii": (
            "[Docker PC Gazebo / USB Cam] --(/camera/image_raw, SensorDataQoS)--> [Jetson: line_follower_node (OpenCV)]\n"
            "[Jetson: line_follower_node] --(/cmd_vel, Reliable)-----------------> [Docker PC Gazebo / Base]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan node line follower:",
            "ros2 run diffbot_line_follower line_follower --ros-args -p image_topic:=/camera/image_raw -p kp_steer:=0.004",
            "# Pantau perintah kemudi:",
            "ros2 topic echo /cmd_vel",
        ],
        "expected_output": (
            "Saat garis gelap berada di kiri pusat citra (cx < w/2), angular.z bernilai positif (belok kiri) "
            "dengan linear.x=0.18. Jika garis hilang (m00 == 0), robot berhenti maju (linear.x=0.0) dan mencari perlahan (angular.z=0.25)."
        ),
        "troubleshooting": [
            "Pada Jetson Nano ARM64 (Ubuntu 20.04, ROS 2 Foxy), selalu pastikan 'import cv2' dieksekusi SEBELUM 'from cv_bridge import CvBridge' untuk mencegah error 'SystemError: initialization of cv_bridge_boost' (sudah diterapkan di line_follower_node.py).",
            "Jika bandwidth citra raw resolusi tinggi membuat delay di Wi-Fi, turunkan resolusi kamera simulasi (misal 320x240 @ 15 FPS) atau gunakan image_transport compressed.",
            "Jika garis tidak terdeteksi di lingkungan terang, sesuaikan nilai threshold (default 70) atau gunakan adaptive thresholding.",
        ],
        "audit_fixes": [
            "Memperbaiki self.sub = create_publisher -> self.pub = create_publisher.",
            "Memperbaiki typo 'o:w' -> '0:w', 'cv2COLOR_BRG2GRAY' -> 'cv2.COLOR_BGR2GRAY', dan 'maks' -> 'mask'.",
            "Menghapus import numpy tidak terpakai dan memakai qos_profile_sensor_data untuk subscriber Image.",
        ],
        "sim2real_notes": (
            "Threshold statis (70) sensitif terhadap bayangan dan pantulan lantai fisik. Untuk sim-to-real "
            "disarankan normalisasi pencahayaan (CLAHE / HSV Value channel) atau Otsu thresholding."
        ),
    },
    {
        "num": 10,
        "slug": "project_10_pid_speed_heading",
        "title": "PID Speed & Heading Controller",
        "level": "Level 2 - Menengah (Kontrol Klasik)",
        "packages": ["diffbot_pid_controller"],
        "executables": ["pid_controller"],
        "status": "VERIFIED",
        "status_note": (
            "3 bug runtime kritis (typo parameter terget_yaw, NameError err_v, AttributeError self.init_v/self.init_w) "
            "telah diperbaiki. Lolos py_compile, colcon build, dan smoke-test Odometry -> /cmd_vel di Jetson Nano."
        ),
        "summary": (
            "Kontroler PID loop-ganda (kecepatan linear v dan heading yaw theta) yang membaca umpan balik "
            "dari /odometry/filtered, dilengkapi anti-windup clamping integral [-1.0, 1.0], pembungkusan sudut "
            "wrap_angle [-pi, pi], dan saturasi aktuator."
        ),
        "jetson_role": (
            "Menjalankan pid_controller secara real-time di Jetson Nano dengan seluruh gain Kp/Ki/Kd "
            "dapat dituning via ROS 2 parameters."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo + EKF yang menerbitkan /odometry/filtered serta "
            "menerima /cmd_vel untuk evaluasi step-response."
        ),
        "nodes": ["pid_controller_node (diffbot_pid_controller.pid_controller_node:main)"],
        "topics_pub": [
            ("/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Sinyal kontrol linear.x [0, 0.6] m/s & angular.z [-1.5, 1.5] rad/s"),
        ],
        "topics_sub": [
            ("/odometry/filtered", "nav_msgs/msg/Odometry", "Reliable (depth=10)", "Feedback kecepatan linear.x & orientasi quaternion robot"),
        ],
        "services_actions": [
            ("-", "-", "Tuning gain melalui parameter ROS 2 saat startup"),
        ],
        "params": [
            ("target_speed / target_yaw", "double", "0.25 m/s / 0.0 rad", "Setpoint kecepatan maju dan sudut heading target"),
            ("kp_v, ki_v, kd_v", "double", "1.2, 0.1, 0.05", "Gain PID loop kecepatan linear"),
            ("kp_w, ki_w, kd_w", "double", "1.8, 0.05, 0.15", "Gain PID loop heading yaw"),
        ],
        "tf_frames": "Yaw diekstrak dari quaternion pose pada frame odom (/odometry/filtered).",
        "qos_notes": "Reliable depth=10. Perhitungan dt menggunakan ROS clock (self.get_clock().now()) dengan guard dt <= 1e-4 untuk mencegah pembagian nol.",
        "graph_ascii": (
            "[Docker PC: Gazebo/EKF] --(/odometry/filtered)--> [Jetson: pid_controller_node]\n"
            "[Jetson: pid_controller_node] --(/cmd_vel)------> [Docker PC: DiffBot Base]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan PID controller (target 0.25 m/s, heading 0.5 rad):",
            "ros2 run diffbot_pid_controller pid_controller --ros-args -p target_speed:=0.25 -p target_yaw:=0.5",
            "# Jika ingin remap ke /odom mentah tanpa EKF:",
            "ros2 run diffbot_pid_controller pid_controller --ros-args -r /odometry/filtered:=/odom",
        ],
        "expected_output": (
            "Output /cmd_vel konvergen halus mendekati setpoint kecepatan 0.25 m/s dan yaw 0.5 rad "
            "tanpa osilasi berlebih."
        ),
        "troubleshooting": [
            "Jika dt selalu besar atau tidak menentu saat simulasi Gazebo memakai sim time, jalankan node dengan '-p use_sim_time:=true'.",
            "Jika tidak ada output /cmd_vel, pastikan /odometry/filtered aktif atau lakukan remapping ke /odom.",
        ],
        "audit_fixes": [
            "Memperbaiki typo parameter 'terget_yaw' -> 'target_yaw' dan topik relatif 'odometry/filtered' -> '/odometry/filtered'.",
            "Memperbaiki bug kritis 'cur_v = self.target_speed - cur_v' -> 'err_v = self.target_speed - cur_v'.",
            "Memperbaiki AttributeError 'self.init_v'/'self.init_w' -> 'self.int_v'/'self.int_w'.",
        ],
        "sim2real_notes": (
            "Suku derivatif (kd) pada robot nyata rentan memperkuat noise encoder/IMU; tambahkan low-pass filter "
            "pada derivatif error dan perhitungkan deadband PWM motor saat migrasi ke hardware."
        ),
    },
    {
        "num": 11,
        "slug": "project_11_docking_apriltag",
        "title": "Docking / AprilTag Alignment",
        "level": "Level 2 - Menengah (Visual Servoing)",
        "packages": ["diffbot_docking"],
        "executables": ["docking"],
        "status": "VERIFIED",
        "status_note": (
            "4 bug runtime kritis di docking_node.py (terget_topic, create_subsciption, math.atn2, self.kp.angular) "
            "telah diperbaiki. Lolos py_compile, colcon build, dan smoke-test PoseStamped -> /cmd_vel di Jetson Nano."
        ),
        "summary": (
            "Kontroler docking presisi dua tahap: fase approach (mendekati target AprilTag hingga jarak "
            "target_dist sambil mengarahkan heading) dan fase fine-alignment (koreksi sudut di tempat hingga "
            "|angle_err| <= 0.08 rad)."
        ),
        "jetson_role": (
            "Menjalankan docking_node di Jetson Nano untuk menghitung perintah pendekatan dan alignment "
            "terhadap pose tag (/tag_pose)."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo + detektor AprilTag (apriltag_ros) yang "
            "mempublikasikan pose relatif tag pada /tag_pose (dalam frame base_link)."
        ),
        "nodes": ["docking_node (diffbot_docking.docking_node:main)"],
        "topics_pub": [
            ("/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Kecepatan approach/alignment menuju dock"),
        ],
        "topics_sub": [
            ("/tag_pose", "geometry_msgs/msg/PoseStamped", "Reliable (depth=10)", "Pose target AprilTag relatif terhadap robot (x depan, y samping)"),
        ],
        "services_actions": [
            ("-", "-", "Kontrol closed-loop langsung dari pose target"),
        ],
        "params": [
            ("target_topic", "string", "'/tag_pose'", "Nama topik PoseStamped target docking"),
            ("target_dist", "double", "0.35", "Jarak berhenti akhir dari dock/tag (meter)"),
            ("kp_linear", "double", "0.7", "Gain proporsional jarak linear"),
            ("kp_angular", "double", "1.4", "Gain proporsional koreksi sudut yaw"),
        ],
        "tf_frames": "Membutuhkan pose target sudah ditransformasi ke frame base_link (x positif maju, y positif kiri).",
        "qos_notes": "Default Reliable depth=10. Pastikan detektor tag melakukan transformasi TF camera_link -> base_link sebelum mempublikasikan /tag_pose.",
        "graph_ascii": (
            "[Docker PC: Gazebo + AprilTag Detector] --(/tag_pose)--> [Jetson: docking_node]\n"
            "[Jetson: docking_node] --(/cmd_vel)-------------------> [Docker PC: DiffBot Base]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan docking node:",
            "ros2 run diffbot_docking docking --ros-args -p target_dist:=0.35",
            "# Uji cepat dengan pose dummy di terminal terpisah:",
            "ros2 topic pub --once /tag_pose geometry_msgs/msg/PoseStamped \"{header: {frame_id: 'base_link'}, pose: {position: {x: 1.0, y: 0.2}}}\"",
        ],
        "expected_output": (
            "Pada x=1.0, y=0.2 (dist=1.02m > 0.35m): linear.x=0.25 (terklamp), angular.z~0.28 rad/s.\n"
            "Ketika dist <= 0.35m dan |angle_err| <= 0.08 rad: linear.x=0.0, angular.z=0.0 (docking selesai)."
        ),
        "troubleshooting": [
            "Jika robot menjauh atau berputar liar, pastikan koordinat /tag_pose sudah dalam konvensi REP-103 base_link (bukan frame optik kamera Z-depan).",
            "Tambahkan timeout di sistem produksi bila tag hilang dari pandangan kamera agar robot berhenti aman.",
        ],
        "audit_fixes": [
            "Memperbaiki typo 'terget_topic' -> 'target_topic', 'create_subsciption' -> 'create_subscription'.",
            "Memperbaiki typo 'math.atn2' -> 'math.atan2' dan 'self.kp.angular' -> 'self.kp_angular'.",
            "Membersihkan dependensi sensor_msgs tidak terpakai pada package.xml.",
        ],
        "sim2real_notes": (
            "Untuk docking pengisian daya (charging dock) fisik, perlu ditambahkan kontrol orientasi normal "
            "permukaan tag (bukan hanya posisi x,y) serta kalibrasi intrinsik kamera agar estimasi jarak akurat."
        ),
    },
    {
        "num": 12,
        "slug": "project_12_slam_toolbox_mapping",
        "title": "2D SLAM Mapping (SLAM Toolbox)",
        "level": "Level 3 - Lanjut (SLAM & Pemetaan)",
        "packages": ["diffbot_slam_helper"],
        "executables": ["map_monitor"],
        "status": "STUB/MONITOR",
        "status_note": (
            "Bug NameError '{know}' -> '{known}' di map_monitor_node.py telah diperbaiki. Paket lolos build, "
            "py_compile, dan smoke-test OccupancyGrid di Jetson Nano. SLAM Toolbox (slam_toolbox) berjalan "
            "sebagai offload di Docker PC (root@dimas)."
        ),
        "summary": (
            "Node edge monitor ringan (map_monitor) untuk memantau pertumbuhan peta 2D OccupancyGrid (/map) "
            "dari SLAM Toolbox: melaporkan dimensi grid (WxH), resolusi (m/px), dan jumlah sel terpetakan "
            "(known cells) setiap kali ukuran peta berubah."
        ),
        "jetson_role": (
            "Menjalankan map_monitor di Jetson Nano untuk memantau progres pemetaan tanpa menguras RAM 3.9 GiB."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo + slam_toolbox (online_async_launch.py) yang "
            "melakukan scan-matching, loop closure, TF map -> odom, dan mempublikasikan /map."
        ),
        "nodes": [
            "map_monitor_node (diffbot_slam_helper.map_monitor_node:main) [Jetson Nano]",
            "async_slam_toolbox_node [Docker PC offload]",
        ],
        "topics_pub": [
            ("(log stdout)", "ROS 2 Logger INFO", "-", "Log pembaruan ukuran peta & rasio known cells"),
        ],
        "topics_sub": [
            ("/map", "nav_msgs/msg/OccupancyGrid", "Reliable (depth=10)", "Peta 2D hasil SLAM Toolbox (-1 unknown, 0 free, 100 occupied)"),
        ],
        "services_actions": [
            ("PC Offload: /slam_toolbox/save_map", "slam_toolbox/srv/SaveMap", "Menyimpan peta hasil pemetaan di Docker PC"),
        ],
        "params": [
            ("-", "-", "-", "Node monitor memakai topik standar /map"),
        ],
        "tf_frames": "map --(SLAM Toolbox di PC)--> odom --> base_link --> lidar_link",
        "qos_notes": (
            "SLAM Toolbox menerbitkan /map dengan Reliable + TransientLocal; subscriber Volatile depth=10 "
            "menerima setiap pembaruan peta berkala. Jika ingin langsung menerima peta statis lama tanpa menunggu update, "
            "aktifkan DurabilityPolicy.TRANSIENT_LOCAL."
        ),
        "graph_ascii": (
            "[Docker PC: Gazebo + slam_toolbox] --(/map: OccupancyGrid)--> [Jetson: map_monitor_node]\n"
            "[Docker PC: slam_toolbox] --(/tf: map->odom)--> [TF2 Tree]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# [Docker PC root@dimas]:",
            "# ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true",
            "# [Jetson Nano]: Jalankan monitor peta:",
            "ros2 run diffbot_slam_helper map_monitor",
            "# [Docker PC] Simpan peta setelah eksplorasi selesai:",
            "# ros2 run nav2_map_server map_saver_cli -f ~/maps/warehouse_map",
        ],
        "expected_output": (
            "[INFO] [map_monitor_node]: Map update: 384x384 @ 0.050m/px | known cells: 41280/147456"
        ),
        "troubleshooting": [
            "Paket slam_toolbox tidak terinstal di Jetson Nano (terkonfirmasi saat audit) demi menjaga RAM < 3.9 GiB; selalu jalankan di Docker PC.",
            "Jika /map tidak muncul di Jetson, pastikan firewall/DDS multicast terbuka dan ROS_DOMAIN_ID=0 sama di kedua mesin.",
        ],
        "audit_fixes": [
            "Memperbaiki bug NameError '{know}' -> '{known}' pada map_monitor_node.py.",
            "Membersihkan dependensi std_msgs tidak terpakai dan melengkapi metadata package.xml/setup.py.",
        ],
        "sim2real_notes": (
            "Kualitas peta SLAM sangat dipengaruhi drift odometri dan ketepatan TF base_link -> lidar_link; "
            "saat berpindah ke robot fisik, kurangi kecepatan putar selama pemetaan awal untuk memaksimalkan loop closure."
        ),
    },
    {
        "num": 13,
        "slug": "project_13_warehouse_nav2_patrol",
        "title": "Autonomous Warehouse Navigation (Nav2)",
        "level": "Level 3 - Lanjut (Nav2 Autonomous Navigation)",
        "packages": ["diffbot_nav2_patrol"],
        "executables": ["patrol_client"],
        "status": "STUB/MONITOR",
        "status_note": (
            "Bug logika kritis pada patrol_client_node.py (tidak mengecek _active & server_is_ready, serta "
            "orientasi yaw selalu 0) telah diperbaiki. Lolos build, py_compile, dan smoke-test ActionClient "
            "di Jetson Nano; Nav2 stack berjalan offload di Docker PC (root@dimas)."
        ),
        "summary": (
            "ActionClient Nav2 (NavigateToPose) yang menjalankan patroli siklik melintasi 4 waypoint gudang "
            "pada frame 'map' secara berurutan, menunggu hasil tiap goal sebelum mengirim waypoint berikutnya."
        ),
        "jetson_role": (
            "Menjalankan patrol_client (ActionClient ringan) di Jetson Nano yang mengirim misi waypoint "
            "melalui action /navigate_to_pose ke Docker PC."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo + Nav2 stack lengkap (map_server, amcl, planner_server, "
            "controller_server, bt_navigator, recoveries_server)."
        ),
        "nodes": [
            "patrol_client_node (diffbot_nav2_patrol.patrol_client_node:main) [Jetson Nano]",
            "bt_navigator / Nav2 stack [Docker PC offload]",
        ],
        "topics_pub": [],
        "topics_sub": [],
        "services_actions": [
            ("Action Client: /navigate_to_pose", "nav2_msgs/action/NavigateToPose", "Mengirim 4 waypoint patroli (x, y, yaw) siklik pada frame map"),
        ],
        "params": [
            ("waypoints (internal)", "list[(x,y,yaw)]", "(1,0,0), (1,1.5,1.57), (0,1.5,3.14), (0,0,0)", "Daftar 4 titik patroli siklik"),
        ],
        "tf_frames": "map --(AMCL)--> odom --> base_link",
        "qos_notes": "ROS 2 Action berjalan di atas service & topic Reliable. Pastikan nav2_msgs terinstal di kedua host (sudah terkonfirmasi terinstal di Jetson Nano).",
        "graph_ascii": (
            "[Jetson: patrol_client_node] ==(Action: /navigate_to_pose)==> [Docker PC: Nav2 bt_navigator]\n"
            "[Docker PC: Nav2] --(/cmd_vel)--> [Docker PC: Gazebo DiffBot]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# [Docker PC root@dimas] Jalankan Gazebo + Nav2 bringup + set Initial Pose AMCL",
            "# [Jetson Nano] Jalankan client patroli Nav2:",
            "ros2 run diffbot_nav2_patrol patrol_client",
            "# Cek ketersediaan action server:",
            "ros2 action list | grep navigate_to_pose",
        ],
        "expected_output": (
            "[INFO] [patrol_client_node]: Kirim waypoint #1: (1.0, 0.0, yaw=0.00)\n"
            "[INFO] [patrol_client_node]: Waypoint #1 selesai\n"
            "[INFO] [patrol_client_node]: Kirim waypoint #2: (1.0, 1.5, yaw=1.57)"
        ),
        "troubleshooting": [
            "Jika muncul log 'Menunggu Nav2 action server /navigate_to_pose...', pastikan lifecycle Nav2 di Docker PC sudah ACTIVE dan Initial Pose AMCL sudah diset.",
            "Jika goal ditolak Nav2, pastikan koordinat waypoint berada di area free (bukan obstacle/inflation) pada peta aktif.",
        ],
        "audit_fixes": [
            "Menambahkan guard 'if self._active: return' dan 'if not self._client.server_is_ready(): return' agar tidak membombardir goal tiap 2 detik.",
            "Memperbaiki konversi orientasi yaw ke quaternion (z=sin(yaw/2), w=cos(yaw/2)) dan menghapus baris duplikat self._active = False.",
        ],
        "sim2real_notes": (
            "Untuk operasional gudang nyata, simpan koordinat waypoint di file YAML eksternal, tangani status "
            "GoalStatus (SUCCEEDED vs ABORTED/CANCELED), dan tambahkan retry/fallback ke docking station saat gagal."
        ),
    },
    {
        "num": 14,
        "slug": "project_14_dynamic_obstacle_rerouting",
        "title": "Dynamic Obstacle Rerouting",
        "level": "Level 3 - Lanjut (Nav2 Costmap & Recovery)",
        "packages": ["diffbot_nav2_reroute"],
        "executables": ["reroute_monitor"],
        "status": "STUB/MONITOR",
        "status_note": (
            "Bug NameError 'last_high' -> 'self.last_high' telah diperbaiki. Paket lolos build, py_compile, "
            "dan smoke-test costmap/cmd_vel di Jetson Nano; Nav2 local costmap & replanning dijalankan di Docker PC."
        ),
        "summary": (
            "Node pemantau (reroute_monitor) untuk mendeteksi lonjakan sel berisiko tinggi (nilai >= 80) pada "
            "/local_costmap/costmap serta transisi status gerak /cmd_vel (MOVE, STOP, STOP/RECOVERY) saat "
            "Nav2 melakukan replanning terhadap rintangan dinamis."
        ),
        "jetson_role": (
            "Menjalankan reroute_monitor di Jetson Nano sebagai edge observer ringan terhadap perilaku "
            "replanning dan recovery Nav2."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo dengan rintangan dinamis + Nav2 (local/global costmap, "
            "DWB/TEB controller, dan behavior tree replanning)."
        ),
        "nodes": [
            "reroute_monitor_node (diffbot_nav2_reroute.reroute_monitor_node:main) [Jetson Nano]",
            "local_costmap / controller_server / bt_navigator [Docker PC offload]",
        ],
        "topics_pub": [
            ("(log stdout)", "ROS 2 Logger INFO", "-", "Log perubahan sel costmap >=80 (delta >=25) dan state cmd_vel"),
        ],
        "topics_sub": [
            ("/local_costmap/costmap", "nav_msgs/msg/OccupancyGrid", "Reliable (depth=10)", "Costmap lokal dinamis Nav2"),
            ("/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Kecepatan keluaran Nav2 untuk deteksi transisi MOVE/STOP/RECOVERY"),
        ],
        "services_actions": [
            ("-", "-", "Monitoring pasif performa rerouting Nav2"),
        ],
        "params": [
            ("threshold internal", "const", "cost >= 80, delta >= 25 sel", "Filter hysteresis agar log tidak banjir"),
        ],
        "tf_frames": "odom -> base_link (frame lokal rolling window /local_costmap).",
        "qos_notes": "Default Reliable depth=10 pada /local_costmap/costmap dan /cmd_vel. Perhatikan frekuensi publish local_costmap agar tidak membebani Wi-Fi Jetson.",
        "graph_ascii": (
            "[Docker PC: Nav2 Local Costmap] --(/local_costmap/costmap)--> [Jetson: reroute_monitor_node]\n"
            "[Docker PC: Nav2 Controller]    --(/cmd_vel)----------------> [Jetson: reroute_monitor_node]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# [Docker PC root@dimas] Jalankan Gazebo + Nav2 + spawn rintangan dinamis di jalur robot",
            "# [Jetson Nano] Jalankan monitor rerouting:",
            "ros2 run diffbot_nav2_reroute reroute_monitor",
        ],
        "expected_output": (
            "[INFO] [reroute_monitor_node]: Local costmap high-risk cells: 142\n"
            "[INFO] [reroute_monitor_node]: Cmd state: STOP/RECOVERY (vx=0.0, wz=0.45)\n"
            "[INFO] [reroute_monitor_node]: Cmd state: MOVE (vx=0.18, wz=-0.22)"
        ),
        "troubleshooting": [
            "Jika /local_costmap/costmap tidak terpublikasi, cek parameter publish_frequency pada nav2_params.yaml di Docker PC.",
            "Pastikan obstacle_layer pada local_costmap menyertakan clearing: true agar jejak rintangan bergerak terhapus setelah lewat.",
        ],
        "audit_fixes": [
            "Memperbaiki bug NameError 'last_high' -> 'self.last_high' di costmap_cb() dan typo tanda baca log.",
            "Menghapus dependensi std_msgs tidak terpakai dan melengkapi metadata package.xml/setup.py.",
        ],
        "sim2real_notes": (
            "Di lingkungan fisik dengan manusia/forklift bergerak, kombinasikan obstacle_layer LiDAR dengan "
            "voxel_layer kamera kedalaman (Proyek #15) dan atur inflation_radius sesuai jarak pengereman aktual."
        ),
    },
    {
        "num": 15,
        "slug": "project_15_multi_sensor_fusion",
        "title": "Multi-Sensor Fusion (LiDAR + Depth Camera)",
        "level": "Level 3 - Lanjut (Persepsi Multi-Sensor)",
        "packages": ["diffbot_sensor_fusion"],
        "executables": ["fusion_monitor"],
        "status": "STUB/MONITOR",
        "status_note": (
            "Paket diffbot_sensor_fusion tersedia di src/ dan telah dibersihkan (memperbaiki bug AttributeError "
            "msg.range_main -> msg.range_min dan msg.heigth -> msg.height, serta menerapkan SensorDataQoS). "
            "Fusi berat pointcloud/voxel/costmap dijalankan sebagai offload di Docker PC (root@dimas)."
        ),
        "summary": (
            "Node edge monitor (fusion_monitor) yang mengawasi kesehatan dan keselarasan dua aliran sensor "
            "utama—LiDAR 2D (/scan) dan kamera kedalaman (/camera/depth/image_raw)—melaporkan jarak minimum "
            "valid LiDAR serta resolusi dan encoding citra kedalaman setiap 2 detik."
        ),
        "jetson_role": (
            "Menjalankan fusion_monitor ringan di Jetson Nano untuk memverifikasi ketersediaan stream "
            "LiDAR + Depth Camera tanpa memproses PointCloud2 berat di RAM 3.9 GiB."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo dengan plugin LiDAR + RGB-D Depth Camera, "
            "depthimage_to_laserscan / pointcloud_to_laserscan, atau Nav2 VoxelLayer/STVL untuk fusi 3D."
        ),
        "nodes": [
            "fusion_monitor_node (diffbot_sensor_fusion.fusion_monitor_node:main) [Jetson Nano]",
            "Gazebo RGB-D + LiDAR / Nav2 VoxelLayer [Docker PC offload]",
        ],
        "topics_pub": [
            ("(log stdout)", "ROS 2 Logger INFO", "-", "Status berkala 0.5 Hz: LiDAR min (m) dan Depth WxH (encoding)"),
        ],
        "topics_sub": [
            ("/scan", "sensor_msgs/msg/LaserScan", "SensorDataQoS (BestEffort)", "Stream jarak LiDAR 2D"),
            ("/camera/depth/image_raw", "sensor_msgs/msg/Image", "SensorDataQoS (BestEffort)", "Stream citra kedalaman (misal 32FC1 / 16UC1)"),
        ],
        "services_actions": [
            ("-", "-", "Monitoring kesehatan stream multi-sensor"),
        ],
        "params": [
            ("scan_topic", "string", "'/scan'", "Topik LaserScan LiDAR"),
            ("depth_topic", "string", "'/camera/depth/image_raw'", "Topik citra depth camera"),
        ],
        "tf_frames": "base_link -> lidar_link & base_link -> camera_link -> camera_depth_optical_frame",
        "qos_notes": "Kedua subscriber memakai qos_profile_sensor_data (BestEffort) agar kompatibel dengan Gazebo sensor plugins dan mencegah backlog antrean citra depth.",
        "graph_ascii": (
            "[Docker PC: Gazebo LiDAR]   --(/scan, SensorDataQoS)-----------------> [Jetson: fusion_monitor_node]\n"
            "[Docker PC: Gazebo Depth]   --(/camera/depth/image_raw, SensorData)--> [Jetson: fusion_monitor_node]\n"
            "[Docker PC: VoxelLayer/Fusion] <--- (Offload komputasi pointcloud berat di PC)"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan monitor fusi LiDAR + Depth di Jetson Nano:",
            "ros2 run diffbot_sensor_fusion fusion_monitor --ros-args -p scan_topic:=/scan -p depth_topic:=/camera/depth/image_raw",
            "# Cek tipe QoS stream dari Docker PC:",
            "ros2 topic info /camera/depth/image_raw -v",
        ],
        "expected_output": (
            "[INFO] [fusion_monitor_node]: Fusion status | LiDAR min: 0.84m | Depth: 640x480 (32FC1)"
        ),
        "troubleshooting": [
            "Jika Depth selalu tampil 'N/A', periksa nama topik depth di Docker PC ('ros2 topic list | grep depth') dan kirim ulang lewat parameter depth_topic.",
            "Hindari menjalankan konversi PointCloud2 resolusi penuh di Jetson Nano 4GB untuk mencegah OOM; selalu offload ke Docker PC atau lakukan downsampling.",
        ],
        "audit_fixes": [
            "Memperbaiki AttributeError 'msg.range_main' -> 'msg.range_min' dan 'msg.heigth' -> 'msg.height'.",
            "Memperbaiki format log ('m' dan tanda kurung tutup) serta mengganti QoS kedua subscriber ke qos_profile_sensor_data.",
            "Menghapus dependensi nav_msgs tidak terpakai pada package.xml.",
        ],
        "sim2real_notes": (
            "Fusi LiDAR + Depth Camera mengatasi keterbatasan masing-masing sensor (LiDAR 2D tak melihat meja "
            "menggantung, kamera depth rentan sinar matahari/kaca). Kalibrasi ekstrinsik TF antar sensor dan "
            "sinkronisasi waktu (ApproximateTimeSynchronizer) sangat krusial di robot fisik."
        ),
    },
    {
        "num": 16,
        "slug": "project_16_arm_pick_place_moveit2",
        "title": "6-DOF Robot Arm Pick-and-Place (MoveIt 2)",
        "level": "Level 3 - Lanjut (Manipulasi & MoveIt 2)",
        "packages": ["diffbot_arm_pick_place"],
        "executables": ["pick_place_client"],
        "status": "STUB/MONITOR",
        "status_note": (
            "Typo nama node 'pick_place_clint_node' dan format log telah diperbaiki. Lolos build, py_compile, "
            "dan smoke-test penerbitan /arm/target_pose & /arm/task_state di Jetson Nano. MoveIt 2 move_group "
            "dan simulasi lengan 6-DOF dijalankan offload di Docker PC (root@dimas)."
        ),
        "summary": (
            "Node client sekuens pick-and-place 6 tahap (APPROACH_PICK -> PICK -> LIFT -> APPROACH_PLACE -> "
            "PLACE -> RETREAT) yang menerbitkan pose target end-effector (/arm/target_pose) dan state tugas "
            "(/arm/task_state) setiap 3 detik untuk dieksekusi oleh MoveIt 2 di Docker PC."
        ),
        "jetson_role": (
            "Menjalankan pick_place_client ringan di Jetson Nano sebagai orchestrator urutan target pose "
            "dan status tugas manipulasi."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan MoveIt 2 (move_group, OMPL planner, IK solver, collision "
            "checking) serta simulasi Gazebo/RViz lengan 6-DOF yang mengonsumsi /arm/target_pose."
        ),
        "nodes": [
            "pick_place_client_node (diffbot_arm_pick_place.pick_place_client_node:main) [Jetson Nano]",
            "move_group / arm_executor_bridge [Docker PC offload]",
        ],
        "topics_pub": [
            ("/arm/target_pose", "geometry_msgs/msg/PoseStamped", "Reliable (depth=10)", "Target pose end-effector (x,y,z) dalam frame base_link tiap 3 detik"),
            ("/arm/task_state", "std_msgs/msg/String", "Reliable (depth=10)", "Label tahap aktif (APPROACH_PICK..RETREAT)"),
        ],
        "topics_sub": [],
        "services_actions": [
            ("PC Offload: /move_action", "moveit_msgs/action/MoveGroup", "Eksekusi motion planning 6-DOF dilakukan oleh bridge/MoveIt 2 di Docker PC"),
        ],
        "params": [
            ("tasks (internal)", "6 tahap", "Pick (0.35,0,0.15) -> Place (0,0.35,0.15)", "Urutan 6 pose target end-effector"),
        ],
        "tf_frames": "base_link -> link_1..link_6 -> tool0 / ee_link (referensi pose: base_link)",
        "qos_notes": "Reliable depth=10 agar tidak ada transisi tahap pick/place yang terlewat oleh bridge MoveIt 2 di Docker PC.",
        "graph_ascii": (
            "[Jetson: pick_place_client_node]\n"
            "  |--(/arm/target_pose: PoseStamped)--> [Docker PC: MoveIt 2 Bridge / move_group]\n"
            "  |--(/arm/task_state: String)--------> [Docker PC: Gripper / State Monitor]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Jalankan pick-and-place task publisher di Jetson Nano:",
            "ros2 run diffbot_arm_pick_place pick_place_client",
            "# Verifikasi output topik di terminal lain:",
            "ros2 topic echo /arm/task_state",
            "ros2 topic echo /arm/target_pose --once",
        ],
        "expected_output": (
            "[INFO] [pick_place_client_node]: Task [1/6] APPROACH_PICK: (0.35, 0.0, 0.35)\n"
            "[INFO] [pick_place_client_node]: Task [2/6] PICK: (0.35, 0.0, 0.15)"
        ),
        "troubleshooting": [
            "Paket moveit_msgs tidak terinstal di Jetson Nano (terkonfirmasi saat audit); oleh karena itu node edge memakai antarmuka PoseStamped + String yang netral dan ringan.",
            "Pastikan pose target berada dalam workspace kinematik lengan 6-DOF yang digunakan di Docker PC agar IK tidak gagal.",
        ],
        "audit_fixes": [
            "Memperbaiki typo nama node 'pick_place_clint_node' -> 'pick_place_client_node' dan menutup kurung pada string log.",
            "Melengkapi metadata description & license di package.xml dan setup.py.",
        ],
        "sim2real_notes": (
            "Pada lengan robot fisik, timer terbuka 3 detik harus diganti dengan sinkronisasi Action feedback "
            "(menunggu trajektori selesai dan konfirmasi gripper tertutup) serta deteksi objek berbasis kamera."
        ),
    },
    {
        "num": 17,
        "slug": "project_17_ik_trajectory_recorder",
        "title": "Inverse Kinematics & Trajectory Recorder",
        "level": "Level 3 - Lanjut (Manipulasi & Replay)",
        "packages": ["diffbot_arm_trajectory"],
        "executables": ["trajectory_recorder"],
        "status": "VERIFIED",
        "status_note": (
            "Kode trajectory_recorder_node.py bersih; lolos py_compile, colcon build, dan smoke-test "
            "mode record & mode replay JSON end-to-end bersama pick_place_client di Jetson Nano."
        ),
        "summary": (
            "Node dwi-mode (record dan replay) untuk merekam rangkaian pose end-effector dari /arm/target_pose "
            "ke file JSON terstruktur serta memutarnya kembali ke /arm/replay_pose disertai status progres "
            "/arm/trajectory_status."
        ),
        "jetson_role": (
            "Menjalankan trajectory_recorder secara penuh di Jetson Nano untuk merekam waypoint pose ke JSON "
            "dan memutar ulang ke solver IK di Docker PC."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan solver Inverse Kinematics (MoveIt 2 / KDL / Trac-IK) "
            "yang berlangganan /arm/replay_pose untuk menggerakkan sendi lengan."
        ),
        "nodes": ["trajectory_recorder_node (diffbot_arm_trajectory.trajectory_recorder_node:main)"],
        "topics_pub": [
            ("/arm/replay_pose", "geometry_msgs/msg/PoseStamped", "Reliable (depth=10)", "Waypoint pose yang diputar ulang setiap 2 detik pada mode replay"),
            ("/arm/trajectory_status", "std_msgs/msg/String", "Reliable (depth=10)", "Indikator progres REPLAY_i/N"),
        ],
        "topics_sub": [
            ("/arm/target_pose", "geometry_msgs/msg/PoseStamped", "Reliable (depth=10)", "Sumber pose yang direkam saat mode='record'"),
        ],
        "services_actions": [
            ("-", "-", "Konfigurasi mode & path file melalui ROS 2 parameter"),
        ],
        "params": [
            ("mode", "string", "'record'", "Mode operasi: 'record' atau 'replay'"),
            ("file_path", "string", "'/tmp/arm_trajectory.json'", "Path file JSON penyimpanan trajektori"),
        ],
        "tf_frames": "Menyimpan frame_id dari header pesan (default 'base_link').",
        "qos_notes": "Reliable depth=10 agar seluruh titik trajektori terekam dan diputar ulang tanpa kehilangan urutan.",
        "graph_ascii": (
            "Mode RECORD:\n"
            "  [pick_place_client] --(/arm/target_pose)--> [trajectory_recorder] --> (arm_trajectory.json)\n"
            "Mode REPLAY:\n"
            "  (arm_trajectory.json) --> [trajectory_recorder] --(/arm/replay_pose)--> [Docker PC IK Solver]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Langkah 1 (Record): Jalankan pick_place_client & recorder bersamaan:",
            "ros2 run diffbot_arm_trajectory trajectory_recorder --ros-args -p mode:=record -p file_path:=/tmp/arm_trajectory.json",
            "# Langkah 2 (Replay): Putar ulang trajektori tersimpan:",
            "ros2 run diffbot_arm_trajectory trajectory_recorder --ros-args -p mode:=replay -p file_path:=/tmp/arm_trajectory.json",
            "# Pantau hasil replay:",
            "ros2 topic echo /arm/trajectory_status",
        ],
        "expected_output": (
            "Mode record: [INFO] [trajectory_recorder_node]: Terekam #1: (0.35, 0.00, 0.35)\n"
            "Mode replay: [INFO] [trajectory_recorder_node]: Replay REPLAY_1/6: (0.35, 0.00, 0.35)"
        ),
        "troubleshooting": [
            "Jika mode replay tidak menerbitkan pesan, periksa keberadaan dan isi file JSON ('cat /tmp/arm_trajectory.json').",
            "Catatan: /tmp akan terhapus setelah reboot; simpan ke direktori workspace/data untuk perekaman permanen.",
        ],
        "audit_fixes": [
            "Memverifikasi kode bebas bug sintaks/runtime serta melengkapi metadata package.xml dan setup.py.",
        ],
        "sim2real_notes": (
            "Versi produksi sebaiknya juga merekam orientasi quaternion lengkap (qx, qy, qz, qw) dan sudut sendi "
            "(JointState) agar replay deterministik dan terhindar dari ambiguitas solusi IK multi-cabang."
        ),
    },
    {
        "num": 18,
        "slug": "project_18_fleet_dispatch_amr",
        "title": "Fleet Dispatch Simulator (2+ AMR)",
        "level": "Level 3 - Lanjut (Koordinasi Armada)",
        "packages": ["diffbot_fleet_dispatch"],
        "executables": ["fleet_dispatcher"],
        "status": "VERIFIED",
        "status_note": (
            "Kode fleet_dispatcher_node.py bersih; lolos py_compile, colcon build, dan uji arbitrase antrean "
            "FIFO + deadlock guard untuk amr_1 & amr_2 secara langsung di Jetson Nano."
        ),
        "summary": (
            "Koordinator armada (fleet dispatcher) untuk 2+ AMR yang mengelola akses eksklusif koridor sempit "
            "menggunakan antrean FIFO: menerima permintaan ENTER_CORRIDOR / RELEASE_CORRIDOR dan menerbitkan "
            "izin GO_CORRIDOR, WAIT_DEADLOCK_GUARD, atau STANDBY per robot."
        ),
        "jetson_role": (
            "Menjalankan fleet_dispatcher secara penuh di Jetson Nano sebagai edge traffic controller "
            "berlatensi rendah (siklus penjadwalan 1.5 detik)."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan simulasi multi-AMR (namespace /amr_1, /amr_2 di Gazebo + Nav2) "
            "yang mengirim /<amr>/zone_request dan mematuhi /<amr>/dispatch_cmd."
        ),
        "nodes": ["fleet_dispatcher_node (diffbot_fleet_dispatch.fleet_dispatcher_node:main)"],
        "topics_pub": [
            ("/amr_1/dispatch_cmd", "std_msgs/msg/String", "Reliable (depth=10)", "Perintah status untuk AMR 1: GO_CORRIDOR | WAIT_DEADLOCK_GUARD | STANDBY"),
            ("/amr_2/dispatch_cmd", "std_msgs/msg/String", "Reliable (depth=10)", "Perintah status untuk AMR 2"),
            ("/fleet/zone_status", "std_msgs/msg/String", "Reliable (depth=10)", "Ringkasan pemilik koridor aktif & isi antrean FIFO"),
        ],
        "topics_sub": [
            ("/amr_1/zone_request", "std_msgs/msg/String", "Reliable (depth=10)", "Permintaan masuk/keluar koridor dari AMR 1"),
            ("/amr_2/zone_request", "std_msgs/msg/String", "Reliable (depth=10)", "Permintaan masuk/keluar koridor dari AMR 2"),
        ],
        "services_actions": [
            ("-", "-", "Protokol arbitrase berbasis pesan teks deterministik"),
        ],
        "params": [
            ("robots (internal)", "list[str]", "['amr_1', 'amr_2']", "Daftar ID armada yang dikelola dispatcher"),
        ],
        "tf_frames": "Koordinasi logis level armada; navigasi masing-masing AMR di PC memakai namespace TF terpisah.",
        "qos_notes": "Reliable depth=10 wajib digunakan agar sinyal ENTER_CORRIDOR dan RELEASE_CORRIDOR tidak hilang di jaringan.",
        "graph_ascii": (
            "[amr_1] --(/amr_1/zone_request)--> [Jetson: fleet_dispatcher_node] --(/amr_1/dispatch_cmd)--> [amr_1]\n"
            "[amr_2] --(/amr_2/zone_request)--> [Jetson: fleet_dispatcher_node] --(/amr_2/dispatch_cmd)--> [amr_2]\n"
            "                                   [Jetson: fleet_dispatcher_node] --(/fleet/zone_status)---> [Monitor]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Terminal 1: Jalankan fleet dispatcher",
            "ros2 run diffbot_fleet_dispatch fleet_dispatcher",
            "# Terminal 2: Simulasikan kedua AMR meminta koridor bersamaan:",
            "ros2 topic pub --once /amr_1/zone_request std_msgs/msg/String \"{data: 'ENTER_CORRIDOR'}\"",
            "ros2 topic pub --once /amr_2/zone_request std_msgs/msg/String \"{data: 'ENTER_CORRIDOR'}\"",
            "# Setelah amr_1 selesai, lepaskan koridor agar amr_2 masuk:",
            "ros2 topic pub --once /amr_1/zone_request std_msgs/msg/String \"{data: 'RELEASE_CORRIDOR'}\"",
        ],
        "expected_output": (
            "[INFO] [fleet_dispatcher_node]: Fleet status | owner=amr_1 queue=['amr_2']\n"
            "(amr_1 menerima GO_CORRIDOR, amr_2 menerima WAIT_DEADLOCK_GUARD)\n"
            "Setelah RELEASE_CORRIDOR dari amr_1:\n"
            "[INFO] [fleet_dispatcher_node]: Fleet status | owner=amr_2 queue=[]"
        ),
        "troubleshooting": [
            "Jika koridor terkunci permanen karena satu AMR terputus sebelum mengirim RELEASE_CORRIDOR, kirim RELEASE_CORRIDOR manual atau tambahkan lease-timeout pada pengembangan lanjut.",
            "Pastikan penulisan string perintah persis 'ENTER_CORRIDOR' atau 'RELEASE_CORRIDOR' (case-insensitive di kode).",
        ],
        "audit_fixes": [
            "Menghapus dependensi geometry_msgs tidak terpakai pada package.xml dan melengkapi metadata package.xml/setup.py.",
        ],
        "sim2real_notes": (
            "Untuk armada gudang nyata, tambahkan heartbeat/lease timeout per AMR agar robot yang mati mendadak "
            "tidak menyebabkan deadlock permanen, serta perluas daftar zona dari satu koridor ke graf persimpangan."
        ),
    },
    {
        "num": 19,
        "slug": "project_19_search_rescue_frontier",
        "title": "Search & Rescue + Frontier Exploration",
        "level": "Level 3 - Lanjut (Eksplorasi Otonom)",
        "packages": ["diffbot_frontier_rescue"],
        "executables": ["frontier_rescue"],
        "status": "VERIFIED",
        "status_note": (
            "Kode frontier_rescue_node.py bersih; lolos py_compile, colcon build, serta uji deteksi frontier "
            "OccupancyGrid dan logging target /rescue/detections secara langsung di Jetson Nano."
        ),
        "summary": (
            "Node eksplorasi frontier dan pencatatan misi SAR: memindai OccupancyGrid (/map) untuk menemukan sel "
            "bebas (0) yang bertetangga dengan sel belum diketahui (-1), mempublikasikan kandidat titik eksplorasi "
            "(/explore/goal_candidate), serta mencatat deteksi korban/target unik (/rescue/detections -> /rescue/report)."
        ),
        "jetson_role": (
            "Menjalankan frontier_rescue secara langsung di Jetson Nano (sampling grid stride=2 menjaga CPU "
            "dan memori tetap hemat pada peta berukuran besar)."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan Gazebo + SLAM Toolbox (/map) + Nav2 (mengeksekusi goal "
            "eksplorasi) + detektor visual/termal yang mempublikasikan /rescue/detections."
        ),
        "nodes": ["frontier_rescue_node (diffbot_frontier_rescue.frontier_rescue_node:main)"],
        "topics_pub": [
            ("/explore/goal_candidate", "geometry_msgs/msg/PoseStamped", "Reliable (depth=10)", "Koordinat (x,y) kandidat frontier terpilih pada frame peta"),
            ("/rescue/report", "std_msgs/msg/String", "Reliable (depth=10)", "Laporan jumlah & label target SAR unik yang ditemukan"),
        ],
        "topics_sub": [
            ("/map", "nav_msgs/msg/OccupancyGrid", "Reliable (depth=10)", "Peta 2D dari SLAM Toolbox"),
            ("/rescue/detections", "std_msgs/msg/String", "Reliable (depth=10)", "Label deteksi target SAR dari subsistem persepsi"),
        ],
        "services_actions": [
            ("-", "-", "Kandidat goal dapat dijembatani ke Nav2 /navigate_to_pose"),
        ],
        "params": [
            ("stride internal", "int", "step = 2", "Subsampling grid 2x2 untuk efisiensi CPU di Jetson Nano"),
        ],
        "tf_frames": "Koordinat kandidat goal diterbitkan dalam frame msg.header.frame_id (default 'map').",
        "qos_notes": "Default Reliable depth=10 pada seluruh topik. Pada peta sangat besar (>1000x1000), pertimbangkan memperbesar step atau memakai NumPy vectorization.",
        "graph_ascii": (
            "[Docker PC: SLAM Toolbox] --(/map)---------------> [Jetson: frontier_rescue_node] --(/explore/goal_candidate)--> [Nav2]\n"
            "[Persepsi / Detektor]     --(/rescue/detections)-> [Jetson: frontier_rescue_node] --(/rescue/report)-----------> [Operator]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Terminal 1: Jalankan frontier_rescue",
            "ros2 run diffbot_frontier_rescue frontier_rescue",
            "# Terminal 2: Uji pencatatan deteksi SAR:",
            "ros2 topic pub --once /rescue/detections std_msgs/msg/String \"{data: 'VICTIM_ZONE_A'}\"",
            "# Pantau laporan dan kandidat frontier:",
            "ros2 topic echo /rescue/report",
            "ros2 topic echo /explore/goal_candidate",
        ],
        "expected_output": (
            "[INFO] [frontier_rescue_node]: Frontiers=24 | Next candidate=(1.45, -0.35) | Targets=0\n"
            "[INFO] [frontier_rescue_node]: Rescue logged: TOTAL=1 | LATEST=VICTIM_ZONE_A"
        ),
        "troubleshooting": [
            "Jika kandidat frontier tidak muncul, pastikan /map memiliki sel free (0) yang bersebelahan langsung dengan sel unknown (-1).",
            "Saat terhubung ke Nav2, filter kandidat frontier yang berada terlalu dekat dinding atau dalam inflation zone.",
        ],
        "audit_fixes": [
            "Memverifikasi kode bebas bug sintaks/runtime serta melengkapi metadata package.xml dan setup.py.",
        ],
        "sim2real_notes": (
            "Implementasi saat ini memilih titik tengah daftar frontier; untuk misi SAR nyata gunakan clustering "
            "frontier (connected components) dan fungsi utilitas information-gain dibagi jarak tempuh robot."
        ),
    },
    {
        "num": 20,
        "slug": "project_20_sim2real_readiness",
        "title": "Sim-to-Real Pipeline Readiness (Domain Randomization + Rosbag Replay)",
        "level": "Level 3 - Lanjut (Validasi & Integrasi)",
        "packages": ["diffbot_sim2real_readiness"],
        "executables": ["readiness_checker"],
        "status": "STUB/MONITOR",
        "status_note": (
            "Dead code block di readiness_checker_node.py telah dibersihkan dan <depend>geometry_msgs</depend> "
            "ditambahkan ke package.xml. Lolos build, py_compile, dan smoke-test status CHECK_STREAM/READY_FOR_BAG_AUDIT "
            "di Jetson Nano; domain randomization Gazebo & replay rosbag penuh dijalankan di Docker PC."
        ),
        "summary": (
            "Auditor kesiapan pipeline sim-to-real (readiness_checker) yang memantau kesegaran (freshness) "
            "aliran topik kritis (/scan, /cmd_vel, /arm/target_pose) terhadap batas stale_timeout_sec, lalu "
            "menerbitkan verdict READY_FOR_BAG_AUDIT atau CHECK_STREAM pada /sim2real/readiness_report."
        ),
        "jetson_role": (
            "Menjalankan readiness_checker di Jetson Nano sebagai gatekeeper pre-flight audit sebelum "
            "perekaman rosbag2 atau uji robot fisik."
        ),
        "pc_role": (
            "Docker PC (root@dimas): menjalankan simulasi dengan domain randomization (friksi lantai, noise "
            "LiDAR/IMU, pencahayaan) serta ros2 bag record / ros2 bag play untuk regresi pipeline."
        ),
        "nodes": ["readiness_checker_node (diffbot_sim2real_readiness.readiness_checker_node:main)"],
        "topics_pub": [
            ("/sim2real/readiness_report", "std_msgs/msg/String", "Reliable (depth=10)", "Verdict berkala 0.33 Hz: READY_FOR_BAG_AUDIT atau CHECK_STREAM + umur pesan"),
        ],
        "topics_sub": [
            ("/scan", "sensor_msgs/msg/LaserScan", "SensorDataQoS (BestEffort)", "Audit aliran sensor LiDAR"),
            ("/cmd_vel", "geometry_msgs/msg/Twist", "Reliable (depth=10)", "Audit aliran aktuasi gerak"),
            ("/arm/target_pose", "geometry_msgs/msg/PoseStamped", "Reliable (depth=10)", "Audit aliran target manipulasi"),
        ],
        "services_actions": [
            ("-", "-", "Audit streaming pasif kompatibel ROS 2 Foxy (mapping tipe eksplisit)"),
        ],
        "params": [
            ("topics", "string_array", "['/scan', '/cmd_vel', '/arm/target_pose']", "Daftar topik wajib yang diaudit kesegarannya"),
            ("stale_timeout_sec", "double", "5.0", "Batas umur pesan maksimum sebelum topik dianggap STALE (detik)"),
        ],
        "tf_frames": "Memverifikasi kontrak lintas subsistem (sensor, base, arm); audit TF dapat dilengkapi via tf2_monitor.",
        "qos_notes": (
            "ROS 2 Foxy belum memiliki GenericSubscription Python seperti Humble; node ini secara sengaja memetakan "
            "tipe pesan eksplisit dengan SensorDataQoS khusus untuk /scan dan Reliable depth=10 untuk topik lainnya."
        ),
        "graph_ascii": (
            "[Sim/Bag Replay: /scan, /cmd_vel, /arm/target_pose] --> [Jetson: readiness_checker_node]\n"
            "[Jetson: readiness_checker_node] --(/sim2real/readiness_report)--> [Pre-Flight Audit / CI]"
        ),
        "commands": [
            "export ROS_DOMAIN_ID=0",
            "source /opt/ros/foxy/setup.bash && source ~/Documents/ros2_ws/install/setup.bash",
            "# Terminal 1: Jalankan readiness checker di Jetson Nano:",
            "ros2 run diffbot_sim2real_readiness readiness_checker --ros-args -p stale_timeout_sec:=5.0",
            "# Terminal 2: Rekam rosbag2 untuk audit sim-to-real:",
            "ros2 bag record /scan /cmd_vel /arm/target_pose /sim2real/readiness_report -o /tmp/sim2real_audit_bag",
            "# Replay rosbag2 (di Docker PC atau Jetson Nano):",
            "ros2 bag play /tmp/sim2real_audit_bag",
        ],
        "expected_output": (
            "Saat belum semua stream aktif:\n"
            "[INFO] [readiness_checker_node]: CHECK_STREAM | /scan=STALE | /cmd_vel=STALE | /arm/target_pose=STALE\n"
            "Saat semua stream segar (< 5.0s):\n"
            "[INFO] [readiness_checker_node]: READY_FOR_BAG_AUDIT | /scan=OK(0.2s,n=15) | /cmd_vel=OK(0.1s,n=30) | /arm/target_pose=OK(1.0s,n=2)"
        ),
        "troubleshooting": [
            "Jika /scan tetap STALE saat ros2 bag play, pastikan QoS override atau publisher bag kompatibel (SensorDataQoS pada subscriber ini kompatibel dengan Reliable & BestEffort).",
            "Saat menambahkan topik baru ke parameter 'topics', pastikan tipe pesannya juga terdaftar di type_map bila bukan std_msgs/String.",
        ],
        "audit_fixes": [
            "Menghapus dead block 'if False else None' dan memindahkan import pesan ke bagian atas file.",
            "Menambahkan <depend>geometry_msgs</depend> yang sebelumnya hilang di package.xml.",
        ],
        "sim2real_notes": (
            "Validasi sim-to-real membutuhkan: (1) kesamaan kontrak topik, frame TF, dan QoS antara sim dan hardware, "
            "(2) pengujian domain randomization di Docker PC, dan (3) regresi deterministic rosbag2 replay sebelum "
            "menyalakan motor pada robot fisik."
        ),
    },
]
