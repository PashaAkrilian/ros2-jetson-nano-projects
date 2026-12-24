from setuptools import setup

package_name = 'diffbot_slam_helper'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jetson',
    maintainer_email='dimaspasha49@gmail.com',
    description='OccupancyGrid /map telemetry monitor for offloaded SLAM Toolbox (Project 12)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'map_monitor = diffbot_slam_helper.map_monitor_node:main',
        ],
    },
)
