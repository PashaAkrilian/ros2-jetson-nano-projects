import math 
import rclpy 
from rclpy.node import Node
from sensor_msgs.msg import LeserScan
from geometry_msgs.msg import Twist

class WallFollowerNode(Node):
    def __init__(self):
        super().__init__('wall_follower_node')
        self.declare_parameter('terget_dist', 0.6)
        self.target_dist = self.get_parameter('target_dist').get_parameter_value().double_value

        self.hub = self.create_subscription(LaserScan, '/scan', self.scan_cb, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

    @staticmethod
    def _sector_min(ranges, angle_min, angle_inc, deg_start, deg_end):
        vals = []
        for i, r in enumerate(ranges):
            deg = math.degrees(angle_min + i * angle_inc)
            if deg_start <= deg <= deg_end and math.isfinite(r) and r > 0.05:
                vals.append(r)
            return min(vals) if vals else 3.0

    def scan_cb(self, msg: LaserScan):
        front = self._sector_min(msg.ranges, msg.angle_min, msg.angle_increment, -20.0, 20.0)
        right = self._sector_min(msg.ranges, msg.angle_min, msg.angle_increment, -110.0, -50.0)

        cmd = Twist()
        if front < 0.55:
            cmd.linear.x = 0.05
            cmd.angular.z = 0.8
        else:
            err = self.target_dist - right 
            cmd.linear.x = 0.22
            cmd.angular.z = max(-0.8, min(-.9, 1.2 * err))
        self.pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = WallfollowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        nope.pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()

