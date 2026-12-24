from setuptools import setup

package_name = 'telemetry_logger'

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
    description='Custom telemetry publisher and CSV logger with ResetLogger service (Project 03)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'telemetry_publisher = telemetry_logger.telemetry_publisher:main',
            'telemetry_logger = telemetry_logger.logger_node:main',
        ],
    },
)
