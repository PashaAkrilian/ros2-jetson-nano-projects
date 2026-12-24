import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist


class DwaLiteAvoidance(Node):
    def __init__(self):
        super().__init__('dwa_lite_avoidance')
        self.declare_parameter('desired_speed', 0.28)
        self.declare_parameter('safe_dist', 0.65)
        self.declare_parameter('num_candidates', 15)

        self.desired_speed = self.get_parameter('desired_speed').get_parameter_value().double_value
        self.safe_dist = self.get_parameter('safe_dist').get_parameter_value().double_value
        self.num_candidates = self.get_parameter('num_candidates').get_parameter_value().integer_value

        self.sub = self.create_subscription(
            LaserScan, '/scan', self.scan_cb, qos_profile_sensor_data
        )
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

    @staticmethod
    def _sector_min(ranges, angle_min, angle_inc, deg_start, deg_end):
        vals = []
        for i, r in enumerate(ranges):
            deg = math.degrees(angle_min + i * angle_inc)
            if deg_start <= deg <= deg_end and math.isfinite(r) and r > 0.05:
                vals.append(r)
        return min(vals) if vals else 4.0

    def scan_cb(self, msg: LaserScan):
        front_min = self._sector_min(msg.ranges, msg.angle_min, msg.angle_increment, -45.0, 45.0)

        # Evaluasi kandidat kecepatan sudut (DWA-lite / scoring berbasis clearance & heading)
        w_min, w_max = -1.2, 1.2
        best_cmd = Twist()
        best_score = -1e9

        for idx in range(self.num_candidates):
            w = w_min + (w_max - w_min) * idx / max(1, self.num_candidates - 1)
            center_deg = math.degrees(w * 0.6)
            clearance = self._sector_min(
                msg.ranges,
                msg.angle_min,
                msg.angle_increment,
                center_deg - 20.0,
                center_deg + 20.0,
            )
            heading_penalty = abs(w) * 0.35
            collision_penalty = -10.0 if clearance < self.safe_dist else 0.0
            score = clearance - heading_penalty + collision_penalty

            if score > best_score:
                best_score = score
                best_cmd.angular.z = w
                best_cmd.linear.x = self.desired_speed if front_min >= self.safe_dist else 0.06

        self.pub.publish(best_cmd)


def main(args=None):
    rclpy.init(args=args)
    node = DwaLiteAvoidance()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()
