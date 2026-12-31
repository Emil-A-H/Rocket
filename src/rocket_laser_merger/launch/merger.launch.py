"""Start the merger with distance correction. Does not start any motors.

By default it publishes on /merged_corrected, so it can run next to the
students' merger. To replace that one, start this with merged_topic:=/merged.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = os.path.join(
        get_package_share_directory('rocket_laser_merger'), 'config', 'merger.yaml')
    merged_topic = LaunchConfiguration('merged_topic')
    publish_tf = IfCondition(LaunchConfiguration('publish_tf'))

    def scanner_position(name, x, yaw):
        # Same positions as in the students' merger.
        return Node(
            package='tf2_ros', executable='static_transform_publisher',
            name=f'{name}_position',
            arguments=['--x', x, '--z', '0.2', '--yaw', yaw,
                       '--frame-id', 'base_link', '--child-frame-id', name],
            condition=publish_tf)

    return LaunchDescription([
        DeclareLaunchArgument('merged_topic', default_value='/merged_corrected'),
        DeclareLaunchArgument('publish_tf', default_value='true',
                              description='Publish where the scanners sit on the robot'),
        Node(
            package='rocket_laser_merger', executable='rocket_laser_merger_node',
            name='rocket_laser_merger', output='screen',
            parameters=[config, {
                'merged_scan_topic': merged_topic,
                'merged_cloud_topic': [merged_topic, '_cloud'],
            }]),
        scanner_position('laser_frame_front', '0.172', '3.14159265'),
        scanner_position('laser_frame_rear', '-0.172', '0'),
    ])
