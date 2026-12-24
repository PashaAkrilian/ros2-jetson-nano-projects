import math
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose


class PatrolClientNode(Node):
    def __init__(self):
        super().__init__('patrol_client_node')
        self._client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.waypoints = [
            (1.0, 0.0, 0.0),
            (1.0, 1.5, 1.57),
            (0.0, 1.5, 3.14),
            (0.0, 0.0, 0.0),
        ]
        self.idx = 0
        self._active = False
        self.timer = self.create_timer(2.0, self._send_next_goal)

    def _make_pose(self, x, y, yaw):
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.orientation.z = math.sin(yaw / 2.0)
        pose.pose.orientation.w = math.cos(yaw / 2.0)
        return pose

    def _send_next_goal(self):
        if self._active:
            return
        if not self._client.server_is_ready():
            self.get_logger().info('Menunggu Nav2 action server /navigate_to_pose...')
            return

        x, y, yaw = self.waypoints[self.idx]
        goal = NavigateToPose.Goal()
        goal.pose = self._make_pose(x, y, yaw)
        self._active = True
        self.get_logger().info(f'Kirim waypoint #{self.idx + 1}: ({x}, {y}, yaw={yaw:.2f})')

        future = self._client.send_goal_async(goal)
        future.add_done_callback(self._goal_response_cb)

    def _goal_response_cb(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn('Goal ditolak Nav2')
            self._active = False
            return
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self._result_cb)

    def _result_cb(self, future):
        self.get_logger().info(f'Waypoint #{self.idx + 1} selesai')
        self.idx = (self.idx + 1) % len(self.waypoints)
        self._active = False


def main(args=None):
    rclpy.init(args=args)
    node = PatrolClientNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node._client.destroy()
        node.destroy_node()
        rclpy.shutdown()
