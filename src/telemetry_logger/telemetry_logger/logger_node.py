import csv
from pathlib import Path
import rclpy
from rclpy.node import Node
from robot_telemetry_interfaces.msg import Telemetry
from robot_telemetry_interfaces.srv import ResetLogger


class TelemetryLogger(Node):
    def __init__(self):
        super().__init__('telemetry_logger')
        self.declare_parameter('csv_path', '/home/jetson/Documents/ros2_ws/telemetry_log.csv')
        csv_path = self.get_parameter('csv_path').get_parameter_value().string_value
        self.csv_file = Path(csv_path)
        self.count = 0

        self._init_csv()
        self.sub = self.create_subscription(Telemetry, '/robot_telemetry', self.cb_telemetry, 10)
        self.srv = self.create_service(ResetLogger, '/reset_telemetry_log', self.cb_reset)

    def _init_csv(self):
        self.csv_file.parent.mkdir(parents=True, exist_ok=True)
        with self.csv_file.open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['sec', 'nanosec', 'robot_id', 'battery_voltage', 'motor_temp_c', 'linear_speed'])

    def cb_telemetry(self, msg: Telemetry):
        with self.csv_file.open('a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                msg.stamp.sec,
                msg.stamp.nanosec,
                msg.robot_id,
                f'{msg.battery_voltage:.3f}',
                f'{msg.motor_temp_c:.2f}',
                f'{msg.linear_speed:.3f}',
            ])
        self.count += 1

    def cb_reset(self, request, response):
        if request.clear_csv:
            self._init_csv()
            self.count = 0
            response.success = True
            response.message = f'CSV di-reset: {self.csv_file}'
        else:
            response.success = False
            response.message = 'clear_csv=false, tidak ada perubahan.'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = TelemetryLogger()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
