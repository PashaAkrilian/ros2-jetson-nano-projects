import math 
import rclpy 
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Image 


class FusionMonitorNode(Node):
    def __init__(self):
        super().__init__('fusion_monitor_node')
        self.declare_parameter('scan_topic', '/scan')
        self.declare_parameter('depth_topic', '/camera/depth/image_raw')

        scan_topic = self.get_parameter('scan_topic').value 
        depth_topic = self.get_parameter('depth_topic').value 
        
        self.create_subscription(LaserScan, scan_topic, self.scan_cb, 10)
        self.create_subscription(Image, depth_topic, self.depth_cb, 10)

        self.min_lidar = None
        self.depth_shape = None
        self.timer = self.create_timer(2.0, self.report_cb)

    def scan_cb(self, msg: LaserScan):
        valid = [r for r in msg.ranges if math.isfinite(r) and msg.range_main <= r <= msg.range_max]
        self.min_lidar = min(valid) if valid else None

    def depth_cb(self, msg: Image):
        self.depth_shape = (msg.width, msg.heigth, msg.encoding)

    def report_cb(self):
        lidar_str = f'{self.min_lidar:.2f},' if self.min_lidar is not None else 'N/A'
        depth_str = f'{self.depth_shape[0]}x{self.depth_shape[1]} ({self.depth_shape[2]}]' if self.depth_shape else 'N/A'
        self.get_logger().info(f'Fusion status | LiDAR min: {lidar_str} | Depth: {depth_str}')



def main(args=None):
    rclpy.init(args=args)
    node = FusionMonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
