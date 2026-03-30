from setuptools import setup
import os
from glob import glob

package_name = 'llm_robot_interaction'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),

        ('share/' + package_name, ['package.xml']),

        # 🔥 INSTALLER LES FICHIERS DE LANCEMENT
        (os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*.launch.py'))),

        # 🔥 INSTALLER LES URDF *ET* LES XACRO !!
        (os.path.join('share', package_name, 'urdf'),
            glob(os.path.join('urdf', '*.urdf*'))),

        # 🔥 INSTALLER LES FICHIERS RVIZ
        (os.path.join('share', package_name, 'rviz'),
            glob(os.path.join('rviz', '*.rviz'))),
    ],

    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='islem',
    maintainer_email='islem@example.com',

    description='Interaction Humain-Robot avec LLM Avancé et Reconnaissance Vocale',
    license='Apache License 2.0',

    entry_points={
        'console_scripts': [
            'speech_to_text = llm_robot_interaction.speech_to_text_micro:main',
            'keyboard_controller = llm_robot_interaction.keyboard_simple:main',
            'llm_processor = llm_robot_interaction.llm_processor:main',
            'text_to_speech = llm_robot_interaction.text_to_speech:main',
            'robot_controller = llm_robot_interaction.robot_controller:main',
        ],
    },
)
