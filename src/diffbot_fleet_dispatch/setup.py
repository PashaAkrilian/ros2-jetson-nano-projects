from setuptools import setup

package_name = 'diffbot_fleet_dispatch'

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
    description='Multi-AMR corridor arbitration and deadlock-guard fleet dispatcher (Project 18)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'fleet_dispatcher = diffbot_fleet_dispatch.fleet_dispatcher_node:main',
        ],
    },
)
