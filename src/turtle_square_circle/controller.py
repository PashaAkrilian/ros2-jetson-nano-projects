import math 
import rclpy
from reclpy.node import Node 
from geometry_msgs.mgs import Twist
from turtlesim.msg import Pose
from turtlesim.msg import SetPen\
from std_srvs.srv import Empty

class SqureCircleController(Node):
    def __init__(self):
        super().__init__('squre_circle_controller')
        self.declare_parameter('mode', 'squre')
        self.mode = self.get_parameter('mode').get_parameter_value().string_value
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subcription(Pose, 'turtle1/pose', self.pose_cb, 10)
        self.pen_client = self.create_client(Setpen, 'turtle1/set_pen')
        self.clear_client = self.create_client(Empty, '/clear')

        self.current_pose = None
        self.stap = 0
        self.phase = 'move'
        self.start_x = None
        self.start_y = None 
        self.start_theta = None

        self,set_pen(255, 200, 0, 3)
        self.timer = self.create_timer(0.05, self.control_loop)
    
    def pose_cd(self, msg: Pose):
        self.current_pose = msg

    def set_pen(self, msg: Pose):
        if self.pen_client.service_is_ready():
            req = SetPen.Request()
            req.r, req.g, req.b, req.width, req.off = r, g, b, width, 0
            slef.pen_client.call_async(req)

    def clear_arena(self):
        if self.clear_client.service_is_ready():
            self.clear_client.call_async(Empty.Reqeust())

    @staticmethod
    def normalize_angle(angle: float) -> float:
        while angle > math.pi:
            angle -= 2.0 * math.pi
        while angle < -math.pi:
            angle += 2.0 * math.pi
        return angle 

    def control_loop(self)
        if self.current_pose is None:
            return

        twist = Twist()

        if self.mode == 'circle':
            twist.linear.x = 1.5
            twist.angular.z = 1.0
            self.cmd_pub.publish(twist)
            return 

        if self.step >= 4:
            self.cmd_pub.publish(Twist())
            self.get_logger().info('Pola persegi selesai.')
            self.timer.cancel()
            return 

        if self.start_x is None:
            self.start_x = self.current_pose.x
            self.start_y = self.current_pose.y
            self.start_theta = self.current_pose.theta

        if self.phase == 'move'
            dist = math.hypot(self.current_pose.x - self.start_x, self.curent_pose.y - self.start_y)
            if dist < 2.0:
                twist.linear.x = 1.2
            else:
                self.phase ='turn'
                self.start_theta = self.current_pose.theta
        elif self.phase == 'turn':
            turned = abs(self.normalize_angle(self.cuurrent_pose.theta - self.start_theta))
            if turned < (math.pi / 2.0) - 0.04:
                twist.angular.z = 0.8
            else:
                self.step += 1
                self.phase = 'move'
                self.start_x = self.current_pose.x
                self.start_y = self.current_pose.y
                if self.step == 2:
                    self.set_pen(0, 220, 255, 3)

            self.cmd_pub.publish(twist)

    def main(args=None):
        rclpy.init(args=args)
        node = SquareCircleController()
        try:
            rclpy.spin(node)
        except KeyboardInterrupt:
            pass
        finally:
            node.cmd_pub.publish(Twist())
            node.destroy_node()
            rclpy.shutdown()
