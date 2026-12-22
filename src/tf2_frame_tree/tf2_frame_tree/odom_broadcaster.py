import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


class OdomBroadcaster(Node):
    def __init__(self):
        super().__init__('odom_broadcaster')
        self.broadcaster = TransformBroadcaster(self)
        self.t = 0.0
        self.timer = self.create_timer(0.05, self.broadcast_odom)

    def broadcast_odom(self):
        msg = TransformStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'odom'
        msg.child_frame_id = 'base_link'

        msg.transform.translation.x = 1.5 * math.cos(self.t)
        msg.transform.translation.y = 1.5 * math.sin(self.t)
        msg.transform.translation.z = 0.0

        yaw = self.t + math.pi / 2.0
        msg.transform.rotation.x = 0.0
        msg.transform.rotation.y = 0.0
        msg.transform.rotation.z = math.sin(yaw / 2.0)
        msg.transform.rotation.w = math.cos(yaw / 2.0)

        self.broadcaster.sendTransform(msg)
        self.t += 0.05


def main(args=None):
    rclpy.init(args=args)
    node = OdomBroadcaster()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
