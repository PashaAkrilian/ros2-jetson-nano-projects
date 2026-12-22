import math
import rclpy
from rclpy.node import Node
from robot_telemetry_interfaces.msg import Telemetry


class TelemetryPublisher(Node):
    def __init__(self):
        super().__init__('telemetry_publisher')
        self.pub = self.create_publisher(Telemetry, '/robot_telemetry', 10)
        self.tick = 0
        self.timer = self.create_timer(0.5, self.publish_msg)

    def publish_msg(self):
        msg = Telemetry()
        msg.stamp = self.get_clock().now().to_msg()
        msg.robot_id = 'nano_01'
        msg.battery_voltage = max(10.8, 12.6 - 0.005 * self.tick)
        msg.motor_temp_c = 38.0 + 4.0 * math.sin(self.tick * 0.1)
        msg.linear_speed = 0.8 + 0.3 * math.cos(self.tick * 0.15)
        self.pub.publish(msg)
        self.tick += 1


def main(args=None):
    rclpy.init(args=args)
    node = TelemetryPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
