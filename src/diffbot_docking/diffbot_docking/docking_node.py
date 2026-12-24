import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Twist


class DockingNode(Node):
    def __init__(self):
        super().__init__('docking_node')
        self.declare_parameter('target_topic', '/tag_pose')
        self.declare_parameter('target_dist', 0.35)
        self.declare_parameter('kp_linear', 0.7)
        self.declare_parameter('kp_angular', 1.4)

        topic = self.get_parameter('target_topic').get_parameter_value().string_value
        self.target_dist = self.get_parameter('target_dist').get_parameter_value().double_value
        self.kp_linear = self.get_parameter('kp_linear').get_parameter_value().double_value
        self.kp_angular = self.get_parameter('kp_angular').get_parameter_value().double_value

        self.sub = self.create_subscription(PoseStamped, topic, self.pose_cb, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

    def pose_cb(self, msg: PoseStamped):
        x = msg.pose.position.x
        y = msg.pose.position.y
        dist = math.hypot(x, y)
        angle_err = math.atan2(y, x)

        cmd = Twist()
        if dist > self.target_dist:
            cmd.linear.x = max(0.0, min(0.25, self.kp_linear * (dist - self.target_dist)))
            cmd.angular.z = max(-0.9, min(0.9, self.kp_angular * angle_err))
        elif abs(angle_err) > 0.08:
            cmd.linear.x = 0.0
            cmd.angular.z = max(-0.6, min(0.6, self.kp_angular * angle_err))

        self.pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = DockingNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()
