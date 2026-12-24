from setuptools import setup

package_name = 'diffbot_sensor_fusion'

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
    description='Edge monitor for LiDAR + Depth Camera multi-sensor fusion streams (Project 15)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'fusion_monitor = diffbot_sensor_fusion.fusion_monitor_node:main',
        ],
    },
)
