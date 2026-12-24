from setuptools import setup

package_name = 'diffbot_arm_pick_place'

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
    description='6-DOF robot arm pick-and-place target pose and task state client for MoveIt 2 offload (Project 16)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'pick_place_client = diffbot_arm_pick_place.pick_place_client_node:main',
        ],
    },
)
