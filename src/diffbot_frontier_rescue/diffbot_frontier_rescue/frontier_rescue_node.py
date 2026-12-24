import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String


class FrontierRescueNode(Node):
    def __init__(self):
        super().__init__('frontier_rescue_node')
        self.goal_pub = self.create_publisher(PoseStamped, '/explore/goal_candidate', 10)
        self.report_pub = self.create_publisher(String, '/rescue/report', 10)

        self.create_subscription(OccupancyGrid, '/map', self.map_cb, 10)
        self.create_subscription(String, '/rescue/detections', self.detection_cb, 10)

        self.targets = []
        self.last_frontier = None

    def map_cb(self, msg: OccupancyGrid):
        w = msg.info.width
        h = msg.info.height
        res = msg.info.resolution
        ox = msg.info.origin.position.x
        oy = msg.info.origin.position.y
        data = msg.data

        if w < 3 or h < 3 or not data:
            return

        frontiers = []
        step = 2
        for y in range(1, h - 1, step):
            row_offset = y * w
            for x in range(1, w - 1, step):
                idx = row_offset + x
                if data[idx] != 0:
                    continue
                neighbors = (
                    data[idx - 1],
                    data[idx + 1],
                    data[idx - w],
                    data[idx + w],
                )
                if -1 in neighbors:
                    wx = ox + (x + 0.5) * res
                    wy = oy + (y + 0.5) * res
                    frontiers.append((wx, wy))

        if not frontiers:
            return

        tx, ty = frontiers[len(frontiers) // 2]
        goal = PoseStamped()
        goal.header.frame_id = msg.header.frame_id or 'map'
        goal.header.stamp = self.get_clock().now().to_msg()
        goal.pose.position.x = float(tx)
        goal.pose.position.y = float(ty)
        goal.pose.orientation.w = 1.0
        self.goal_pub.publish(goal)

        if self.last_frontier != (round(tx, 1), round(ty, 1)):
            self.last_frontier = (round(tx, 1), round(ty, 1))
            self.get_logger().info(
                f'Frontiers={len(frontiers)} | Next candidate=({tx:.2f}, {ty:.2f}) | Targets={len(self.targets)}'
            )

    def detection_cb(self, msg: String):
        label = msg.data.strip()
        if label and label not in self.targets:
            self.targets.append(label)
            out = String()
            out.data = f'TOTAL={len(self.targets)} | LATEST={label}'
            self.report_pub.publish(out)
            self.get_logger().info(f'Rescue logged: {out.data}')


def main(args=None):
    rclpy.init(args=args)
    node = FrontierRescueNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
