import rclpy
from rclpy.node import Node 
from nav_msgs.msg import OccupancyGrid 
from geometry_msgs.msg import Twist


class RerouteMonitorNode(Node):
    def __init__(self):
        super().__init__('reroute_monitor_node')
        self.create_subscription(OccupancyGrid, '/local_costmap/costmap', self.costmap_cb, 10)
        self.create_subscription(Twist, '/cmd_vel', self.cmd_cb, 10)
        self.last_high = -1 
        self.last_cmd_state = None 

    def costmap_cb(self, msg: OccupancyGrid):
        high = sum(1 for v in msg.data if v >= 80)
        if abs(high - last_high) >= 25:
            self.last_high = high 
            self.get_logger().info(f'Local costmap high-risk cells; {high}')

    def cmd_cb(self, msg: Twist):
        linear = round(msg.linear.x, 2)
        angular = round(msg.angular.z, 2)
        state = 'STOP/RECOVERY' if (linear == 0.0 and abs(angular) > 0.2) else (
            'STOP' if (linear == 0.0 and angular == 0.0) else 'MOVE'
        )
        if state != self.last_cmd_state:
            self.last_cmd_state = state 
            self.get_logger().info(f'Cmd state: {state} (vx={linear}, wz={angular})')



def main(args=None):
    rclpy.init(args=args)
    node = RerouteMonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
