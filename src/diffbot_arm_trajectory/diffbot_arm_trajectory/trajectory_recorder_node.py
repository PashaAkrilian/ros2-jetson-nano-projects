import json
import os
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String


class TrajectoryRecorderNode(Node):
    def __init__(self):
        super().__init__('trajectory_recorder_node')
        self.declare_parameter('mode', 'record')
        self.declare_parameter('file_path', '/tmp/arm_trajectory.json')

        self.mode = self.get_parameter('mode').value
        self.file_path = self.get_parameter('file_path').value

        self.pub = self.create_publisher(PoseStamped, '/arm/replay_pose', 10)
        self.status_pub = self.create_publisher(String, '/arm/trajectory_status', 10)
        self.points = []

        if self.mode == 'record':
            self.create_subscription(PoseStamped, '/arm/target_pose', self.record_cb, 10)
            self.get_logger().info(f'Mode RECORD aktif -> {self.file_path}')
        else:
            self.points = self._load_points()
            self.idx = 0
            self.timer = self.create_timer(2.0, self.replay_cb)
            self.get_logger().info(f'Mode REPLAY aktif ({len(self.points)} titik) dari {self.file_path}')

    def record_cb(self, msg: PoseStamped):
        p = msg.pose.position
        self.points.append({
            'frame_id': msg.header.frame_id or 'base_link',
            'x': p.x,
            'y': p.y,
            'z': p.z,
        })
        with open(self.file_path, 'w') as f:
            json.dump(self.points, f, indent=2)
        self.get_logger().info(f'Terekam #{len(self.points)}: ({p.x:.2f}, {p.y:.2f}, {p.z:.2f})')

    def _load_points(self):
        if not os.path.exists(self.file_path):
            self.get_logger().warn(f'File {self.file_path} belum ada.')
            return []
        with open(self.file_path, 'r') as f:
            return json.load(f)

    def replay_cb(self):
        if not self.points:
            return
        pt = self.points[self.idx]
        msg = PoseStamped()
        msg.header.frame_id = pt.get('frame_id', 'base_link')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.pose.position.x = float(pt['x'])
        msg.pose.position.y = float(pt['y'])
        msg.pose.position.z = float(pt['z'])
        msg.pose.orientation.w = 1.0
        self.pub.publish(msg)

        st = String()
        st.data = f'REPLAY_{self.idx + 1}/{len(self.points)}'
        self.status_pub.publish(st)

        self.get_logger().info(f'Replay {st.data}: ({pt["x"]:.2f}, {pt["y"]:.2f}, {pt["z"]:.2f})')
        self.idx = (self.idx + 1) % len(self.points)


def main(args=None):
    rclpy.init(args=args)
    node = TrajectoryRecorderNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
