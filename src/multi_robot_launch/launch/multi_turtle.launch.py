from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import EnvironmentVariable, LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    domain_id = LaunchConfiguration('ros_domain_id')

    return LaunchDescription([
        DeclareLaunchArgument(
            'ros_domain_id',
            default_value=EnvironmentVariable('ROS_DOMAIN_ID', default_value='0'),
            description='ROS 2 DDS domain ID untuk komunikasi multi-robot',
        ),
        SetEnvironmentVariable('ROS_DOMAIN_ID', domain_id),
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            namespace='bot_a',
            name='sim',
            output='screen',
            remappings=[
                ('cmd_vel', 'cmd_vel'),
                ('pose', 'pose'),
            ],
        ),
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            namespace='bot_b',
            name='sim',
            output='screen',
            remappings=[
                ('cmd_vel', 'cmd_vel'),
                ('pose', 'pose'),
            ],
        ),
    ])
