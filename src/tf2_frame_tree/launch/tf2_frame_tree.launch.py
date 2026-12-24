from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='tf2_frame_tree',
            executable='odom_broadcaster',
            name='odom_broadcaster',
            output='screen',
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_lidar_tf',
            arguments=['0.10', '0.0', '0.18', '0.0', '0.0', '0.0', 'base_link', 'lidar_link'],
            output='screen',
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_camera_tf',
            arguments=['0.18', '0.0', '0.12', '0.0', '0.0', '0.0', 'base_link', 'camera_link'],
            output='screen',
        ),
    ])
