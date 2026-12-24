import cv2
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge


class LineFollowerNode(Node):
    def __init__(self):
        super().__init__('line_follower_node')
        self.declare_parameter('image_topic', '/camera/image_raw')
        self.declare_parameter('linear_speed', 0.18)
        self.declare_parameter('kp_steer', 0.004)

        topic = self.get_parameter('image_topic').get_parameter_value().string_value
        self.linear_speed = self.get_parameter('linear_speed').get_parameter_value().double_value
        self.kp_steer = self.get_parameter('kp_steer').get_parameter_value().double_value

        self.bridge = CvBridge()
        self.sub = self.create_subscription(
            Image, topic, self.image_cb, qos_profile_sensor_data
        )
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

    def image_cb(self, msg: Image):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        h, w, _ = frame.shape

        # ROI bagian bawah untuk deteksi garis gelap
        roi = frame[int(h * 0.65):h, 0:w]
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 70, 255, cv2.THRESH_BINARY_INV)

        moments = cv2.moments(mask)
        cmd = Twist()
        if moments['m00'] > 0:
            cx = moments['m10'] / moments['m00']
            err = (w / 2.0) - cx
            cmd.linear.x = self.linear_speed
            cmd.angular.z = max(-1.0, min(1.0, self.kp_steer * err))
        else:
            # Garis hilang -> berhenti aman / cari perlahan
            cmd.linear.x = 0.0
            cmd.angular.z = 0.25

        self.pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = LineFollowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()
