from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='llm_robot_interaction',
            executable='speech_to_text',  # ✅ Utilise le NOUVEAU nœud micro
            name='speech_to_text',
            output='screen',
            parameters=[]
        ),
        Node(
            package='llm_robot_interaction',
            executable='llm_processor',  # ✅ NOUVEAU processeur LLM
            name='llm_processor',
            output='screen',
            parameters=[]
        ),
        Node(
            package='llm_robot_interaction',
            executable='text_to_speech',
            name='text_to_speech',
            output='screen',
            parameters=[]
        ),
        Node(
            package='llm_robot_interaction',
            executable='robot_controller',
            name='robot_controller',
            output='screen',
            parameters=[]
        ),
    ])