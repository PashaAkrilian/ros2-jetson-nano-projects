from setuptools import setup

package_name = 'diffbot_wall_follower'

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
    description='Reactive right-hand wall follower using 2D LiDAR LaserScan sectors (Project 07)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'wall_follower = diffbot_wall_follower.wall_follower_node:main',
        ],
    },
)
