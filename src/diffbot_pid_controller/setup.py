from setuptools import setup

package_name = 'diffbot_pid_controller'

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
    description='Dual-loop PID linear speed and heading yaw controller using odometry (Project 10)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'pid_controller = diffbot_pid_controller.pid_controller_node:main',
        ],
    },
)
