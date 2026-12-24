import rclpy 
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String 


class PickPlaceClientNode(Node):
    def __init__(self):
        super().__init__('pick_place_clint_node')
        self.pose_pub = self.create_publisher(PoseStamped, '/arm/target_pose', 10)
        self.state_pub = self.create_publisher(String, '/arm/task_state', 10)

        self.tasks = [
                ('APPROACH_PICK', 0.35, 0.0, 0.35),
                ('PICK', 0.35, 0.0, 0.15),
                ('LIFT', 0.35, 0.0, 0.40),
                ('APPROACH_PLACE', 0.0, 0.35, 0.35),
                ('PLACE', 0.0, 0.35, 0.15),
                ('RETREAT', 0.0, 0.35, 0.40),
        ]
        self.idx = 0
        self.timer = self.create_timer(3.0, self.step_task)

    def step_task(self):
        label, x, y, z = self.tasks [self.idx]

        pose = PoseStamped()
        pose.header.frame_id = 'base_link'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.position.z = float(z)
        pose.pose.orientation.w = 1.0
        self.pose_pub.publish(pose)

        state = String()
        state.data = label
        self.state_pub.publish(state)

        self.get_logger().info(f'Task [{self.idx + 1}/{len(self.tasks)}] {label}: ({x}, {y}, {z}')
        self.idx = (self.idx + 1) % len(self.tasks)


def main(args=None):
    rclpy.init(args=args)
    node = PickPlaceClientNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
