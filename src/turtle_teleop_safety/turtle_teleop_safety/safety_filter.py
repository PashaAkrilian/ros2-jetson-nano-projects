import rclpy 
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

class SafetyFilterNode(Node):
    def __init__(self):
        super().__init__('sefety_filter')

        self.declare_parameter('max_linear_speed', 2.0)
        self.declare_parameter('max_angular_speed', 2.0)
        self.declare_parameter('min_bound', 1.2)
        self.declare_parameter('max_bound', 9.8)

        self.max_lin = self.get_parameter('max_linear_speed').get_parameter_value().double_value
        self.max_ang = self.get_parameter('max_angular_speed').get_parameter_value().double_value
        self.min_bound = self.get_parameter('min_bound').get_parameter_value().double_value 
        self.max_bound = self.get_parameter('max_bound').get_parameter_value().double_value 

        self.pose = None
        self.last_cmd = Twist()
        self.warned_stop = False

        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_cb, 10)
        self.cmd_sub = self.create_subscription(Twist, '/teleop_cmd_vel', self.cmd_cb, 10)
        self.safe_pub = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)

        self.timer = self.create_timer(0.05, self.publish_safe_cmd)

    def pose_cb(self, msg: Pose):
        self.pose = msg

    def cmd_cb(self, msg: Twist):
        self.last_cmd = msg

    @staticmethod
    def clamp(val: float, limit: float) -> float:
        return max(-limit, min(limit, val))

    def publish_safe_cmd(self):
        out = Twist()

        if self.pose is None:
            self.safe_pub.publish(out)
            return 

        lin = self.clamp(self.last_cmd.linear.x, self.max_lin)
        ang = self.clamp(self.last_cmd.angular.z, self.max_ang)

        near_min_x = self.pose.x <= self.min_bound
        near_max_x = self.pose.x >= self.max_bound
        near_min_y = self.pose.y <= self.min_bound
        near_max_y = self.pose.y >= self.max_bound

        if (near_min_x or near_max_x or near_min_y or near_max_y) and lin > 0.0:
            lin = 0.0 
            if not self.warned_stop:
                self.get_logger().warn(
                        f'SAFETY STOP aktf di pose ({self.pose.x:.2f}, {self.pose.y:.2f})'
                )
                self.warned_stop = True
            else:
                self.warned_stop = False 

            out.linear.x = lin
            out.angular.z = ang
            self.safe_pub.publish(out)

def main(args=None):
    rclpy.init(args=args)
    node = SafetyFilterNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.safe_pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdwon()
