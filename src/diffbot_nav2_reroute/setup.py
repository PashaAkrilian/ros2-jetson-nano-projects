from setuptools import setup

package_name = 'diffbot_nav2_reroute'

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
    description='Local costmap high-risk cell and cmd_vel recovery monitor for Nav2 rerouting (Project 14)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'reroute_monitor = diffbot_nav2_reroute.reroute_monitor_node:main',
        ],
    },
)
