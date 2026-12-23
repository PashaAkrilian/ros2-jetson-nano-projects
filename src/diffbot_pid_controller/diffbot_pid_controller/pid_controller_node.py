import math 
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist 

def yaw_from_quat(q):
    siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
    cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny_cosy_cosp, cosy_cosp)


def wrap_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


class PidControllerNode(Node):
    def __init__(self):
        super().__init__('pid_controller_node')

        self.declare_parameter('target_speed', 0.25)
        self.declare_parameter('terget_yaw', 0.0)
        self.declare_parameter('kp_v', 1.2)
        self.declare_parameter('ki_v', 0.1)
        self.declare_parameter('kd_v', 0.05)
        self.declare_parameter('kp_w', 1.8)
        self.declare_parameter('ki_w', 0.05)
        self.declare_parameter('kd_w', 0.15)

        self.target_speed = self.get_parameter('target_speed').get_parameter_value().double_value
        self.target_yaw = self.get_parameter('terget_yaw').get_parameter_value().double_value
        
        self.kp_v = self.get_parameter('kp_v').get_parameter_value().double_value
        self.ki_v = self.get_parameter('ki_v').get_parameter_value().double_value
        self.kd_v = self.get_parameter('kd_v').get_parameter_value().double_value
        
        self.kp_w = self.get_parameter('kp_w').get_parameter_value().double_value
        self.ki_w = self.get_parameter('ki_w').get_parameter_value().double_value
        self.kd_w = self.get_parameter('kd_w').get_parameter_value().double_value

        self.int_v = 0.0
        self.prev_err_v = 0.0 
        self.int_w = 0.0
        self.prev_err_w = 0.0
        self.last_time = self.get_clock().now()

        self.sub = self.create_subscription(Odometry, 'odometry/filtered', self.odom_cb, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

    def odom_cb(self, msg: Odometry):
        now = self.get_clock().now()
        dt = (now - self.last_time).nanoseconds * 1e-9 
        if dt <= 1e-4:
            return
        self.last_time = now

        cur_v = msg.twist.twist.linear.x
        cur_yaw = yaw_from_quat(msg.pose.pose.orientation)

        cur_v = self.target_speed - cur_v 
        err_w = wrap_angle(self.target_yaw - cur_yaw)

        self.init_v = max(-1.0, min(1.0, self.init_v + err_v * dt))
        self.init_w = max(-1.0, min(1.0, self.init_w + err_w * dt))

        deriv_v = (err_v - self.prev_err_v) / dt
        deriv_w = (err_w - self.prev_err_w) / dt

        self.prev_err_v = err_v
        self.prev_err_w = err_w

        out_v = self.kp_v * err_v + self.ki_v * self.init_v + self.kd_v * deriv_v
        out_w = self.kp_w * err_w + self.ki_w * self.init_w + self.kd_w * deriv_w
        
        cmd = Twist()
        cmd.linear.x = max(0.0, min(0.6, out_v))
        cmd.angular.z = max(-1.5, min(1.5, out_w))
        self.pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = PidControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()
