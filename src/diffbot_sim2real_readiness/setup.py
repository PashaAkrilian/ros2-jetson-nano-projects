from setuptools import setup

package_name = 'diffbot_sim2real_readiness'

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
    description='Topic stream freshness and rosbag replay readiness auditor for sim-to-real validation (Project 20)',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'readiness_checker = diffbot_sim2real_readiness.readiness_checker_node:main',
        ],
    },
)
