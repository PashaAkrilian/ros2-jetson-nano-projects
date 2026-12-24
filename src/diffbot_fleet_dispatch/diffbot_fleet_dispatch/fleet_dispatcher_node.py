import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class FleetDispatcherNode(Node):
    def __init__(self):
        super().__init__('fleet_dispatcher_node')
        self.robots = ['amr_1', 'amr_2']
        self.requests = {r: 'IDLE' for r in self.robots}
        self.zone_owner = None
        self.queue = []

        self.cmd_pubs = {
            r: self.create_publisher(String, f'/{r}/dispatch_cmd', 10)
            for r in self.robots
        }
        self.status_pub = self.create_publisher(String, '/fleet/zone_status', 10)

        for r in self.robots:
            self.create_subscription(
                String,
                f'/{r}/zone_request',
                lambda msg, robot=r: self.request_cb(robot, msg),
                10,
            )

        self.timer = self.create_timer(1.5, self.schedule_step)

    def request_cb(self, robot: str, msg: String):
        req = msg.data.strip().upper()
        self.requests[robot] = req
        if req == 'ENTER_CORRIDOR' and robot != self.zone_owner and robot not in self.queue:
            self.queue.append(robot)
        elif req == 'RELEASE_CORRIDOR':
            if self.zone_owner == robot:
                self.zone_owner = None
            if robot in self.queue:
                self.queue.remove(robot)

    def schedule_step(self):
        if self.zone_owner is None and self.queue:
            self.zone_owner = self.queue.pop(0)

        for r in self.robots:
            out = String()
            if self.zone_owner == r:
                out.data = 'GO_CORRIDOR'
            elif r in self.queue:
                out.data = 'WAIT_DEADLOCK_GUARD'
            else:
                out.data = 'STANDBY'
            self.cmd_pubs[r].publish(out)

        status = String()
        status.data = f'owner={self.zone_owner or "NONE"} queue={self.queue}'
        self.status_pub.publish(status)
        self.get_logger().info(f'Fleet status | {status.data}')


def main(args=None):
    rclpy.init(args=args)
    node = FleetDispatcherNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
