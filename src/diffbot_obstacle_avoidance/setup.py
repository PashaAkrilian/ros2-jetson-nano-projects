from setuptools import setup

package_name = 'diffbot_obstacle_avoidance'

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
    description='DWA-lite reactive obstacle avoidance scoring angular velocity candidates (Project 08)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'dwa_lite_avoidance = diffbot_obstacle_avoidance.dwa_lite_avoidance:main',
        ],
    },
)
