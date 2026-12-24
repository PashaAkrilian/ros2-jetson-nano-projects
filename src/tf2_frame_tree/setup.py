import os
from glob import glob
from setuptools import setup

package_name = 'tf2_frame_tree'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jetson',
    maintainer_email='dimaspasha49@gmail.com',
    description='TF2 static and dynamic frame tree broadcaster (odom -> base_link -> lidar_link/camera_link) (Project 04)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'odom_broadcaster = tf2_frame_tree.odom_broadcaster:main',
        ],
    },
)
