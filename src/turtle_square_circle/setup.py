from setuptools import setup

package_name = 'turtle_square_circle'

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
    description='TurtleSim square and circle motion controller (Project 01)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': ['controller = turtle_square_circle.controller:main'],
},
)
