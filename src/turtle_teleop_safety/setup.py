from setuptools import setup

package_name = 'turtle_teleop_safety'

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
    description='Teleop velocity clamping and boundary safety stop filter for TurtleSim (Project 02)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'safety_filter = turtle_teleop_safety.safety_filter:main',
        ],
    },
)
