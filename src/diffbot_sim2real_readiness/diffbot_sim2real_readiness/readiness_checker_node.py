import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class ReadinessCheckerNode(Node):
    def __init__(self):
        super().__init__('readiness_checker_node')
        self.declare_parameter('topics', ['/scan', '/cmd_vel', '/arm/target_pose'])
        self.declare_parameter('stale_timeout_sec', 5.0)

        topics = list(self.get_parameter('topics').value)
        self.stale_timeout = float(self.get_parameter('stale_timeout_sec').value)

        self.last_seen = {t: None for t in topics}
        self.counts = {t: 0 for t in topics}

        for t in topics:
            self.create_subscription(
                String if t.startswith('/arm/task') else rclpy.serialization.cdr_deserializer.__class__,
                t,
                lambda _msg, topic=t: self._on_msg(topic),
                10,
            ) if False else None

        # Gunakan generic-safe subscription via raw callback untuk Foxy
        from rclpy.qos import qos_profile_sensor_data
        from sensor_msgs.msg import LaserScan
        from geometry_msgs.msg import Twist, PoseStamped

        type_map = {
            '/scan': LaserScan,
            '/cmd_vel': Twist,
            '/arm/target_pose': PoseStamped,
        }
        for t in topics:
            msg_type = type_map.get(t, String)
            qos = qos_profile_sensor_data if t == '/scan' else 10
            self.create_subscription(msg_type, t, lambda _msg, topic=t: self._on_msg(topic), qos)

        self.report_pub = self.create_publisher(String, '/sim2real/readiness_report', 10)
        self.timer = self.create_timer(3.0, self._report)

    def _on_msg(self, topic: str):
        self.last_seen[topic] = time.monotonic()
        self.counts[topic] += 1

    def _report(self):
        now = time.monotonic()
        parts = []
        all_ok = True
        for t, ts in self.last_seen.items():
            if ts is None or (now - ts) > self.stale_timeout:
                parts.append(f'{t}=STALE')
                all_ok = False
            else:
                age = now - ts
                parts.append(f'{t}=OK({age:.1f}s,n={self.counts[t]})')

        verdict = 'READY_FOR_BAG_AUDIT' if all_ok else 'CHECK_STREAM'
        msg = String()
        msg.data = f'{verdict} | ' + ' | '.join(parts)
        self.report_pub.publish(msg)
        self.get_logger().info(msg.data)


def main(args=None):
    rclpy.init(args=args)
    node = ReadinessCheckerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
