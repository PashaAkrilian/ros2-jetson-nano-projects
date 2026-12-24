import math
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry


class OdomEkfCompare(Node):
    def __init__(self):
        super().__init__('odom_ekf_compare')
        self.raw_odom = None
        self.ekf_odom = None
        self.create_subscription(Odometry, '/odom', self.cb_raw, 10)
        self.create_subscription(Odometry, '/odometry/filtered', self.cb_ekf, 10)
        self.create_timer(1.0, self.report)

    def cb_raw(self, msg: Odometry):
        self.raw_odom = msg.pose.pose.position

    def cb_ekf(self, msg: Odometry):
        self.ekf_odom = msg.pose.pose.position

    def report(self):
        if self.raw_odom is None or self.ekf_odom is None:
            return
        dx = self.ekf_odom.x - self.raw_odom.x
        dy = self.ekf_odom.y - self.raw_odom.y
        dist = math.hypot(dx, dy)
        self.get_logger().info(
            f'raw=({self.raw_odom.x:.2f},{self.raw_odom.y:.2f}) '
            f'ekf=({self.ekf_odom.x:.2f},{self.ekf_odom.y:.2f}) diff={dist:.3f}m'
        )


def main(args=None):
    rclpy.init(args=args)
    node = OdomEkfCompare()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
