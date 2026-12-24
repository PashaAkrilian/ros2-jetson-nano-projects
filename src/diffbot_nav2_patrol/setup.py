from setuptools import setup

package_name = 'diffbot_nav2_patrol'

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
    description='Nav2 NavigateToPose autonomous warehouse waypoint patrol ActionClient (Project 13)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'patrol_client = diffbot_nav2_patrol.patrol_client_node:main',
        ],
    },
)
