from setuptools import setup

package_name = 'diffbot_arm_trajectory'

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
    description='End-effector pose trajectory JSON recorder and replay publisher (Project 17)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'trajectory_recorder = diffbot_arm_trajectory.trajectory_recorder_node:main',
        ],
    },  
)
