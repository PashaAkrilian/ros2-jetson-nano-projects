from setuptools import setup

package_name = 'diffbot_frontier_rescue'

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
    description='OccupancyGrid frontier goal candidate extractor and rescue detection logger (Project 19)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'frontier_rescue = diffbot_frontier_rescue.frontier_rescue_node:main',
        ],
    },
)
