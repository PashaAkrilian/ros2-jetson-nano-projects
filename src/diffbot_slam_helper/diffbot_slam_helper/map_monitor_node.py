import rclpy 
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid


class MapMonitorNode(Node):
    def __init__(self):
        super().__init__('map_monitor_node')
        self.sub = self.create_subscription(OccupancyGrid, '/map', self.map_cb, 10)
        self.last_shape = None

    def map_cb(self, msg: OccupancyGrid):
        w = msg.info.width
        h = msg.info.height
        res = msg.info.resolution
        if (w, h) != self.last_shape:
            self.last_shape = (w, h)
            known = sum(1 for v in msg.data if v >= 0)
            self.get_logger().info(
                    f'Map update: {w}x{h} @ {res:.3f}m/px | known cells: {know}/{len(msg.data)}'
            )


def main(args=None):
    rclpy.init(args=args)
    node = MapMonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
