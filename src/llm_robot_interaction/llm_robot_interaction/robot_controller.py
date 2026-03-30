#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist, TwistStamped


class RobotController(Node):
    def __init__(self):
        super().__init__('robot_controller')

        # Souscription aux commandes robot
        self.subscription = self.create_subscription(
            String,
            'robot_commands',
            self.command_callback,
            10)

        # Publication cmd_vel pour Gazebo
        self.cmd_vel_publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        # Publication pour RViz (TwistStamped)
        self.cmd_vel_stamped_pub = self.create_publisher(TwistStamped, '/cmd_vel_stamped', 10)

        self.get_logger().info("✨ Contrôleur du robot initialisé avec TwistStamped pour RViz")

    # =====================================================
    # 🟦 FONCTION PRINCIPALE : réception des commandes
    # =====================================================
    def command_callback(self, msg):
        command = msg.data
        self.get_logger().info(f"🛠 Commande reçue : {command}")

        twist = Twist()

        if command == "MOVE_FORWARD":
            twist.linear.x = 0.3

        elif command == "MOVE_BACKWARD":
            twist.linear.x = -0.3

        elif command == "TURN_LEFT":
            twist.angular.z = 0.5

        elif command == "TURN_RIGHT":
            twist.angular.z = -0.5

        elif command == "STOP":
            twist.linear.x = 0.0
            twist.angular.z = 0.0

        # Publier cmd_vel normal (Gazebo)
        self.cmd_vel_publisher.publish(twist)

        # Publier TwistStamped (RViz)
        self.publish_twist_stamped(twist)

    # =====================================================
    # 🟩 Fonction séparée pour publier TwistStamped
    # =====================================================
    def publish_twist_stamped(self, twist):
        ts = TwistStamped()
        ts.header.stamp = self.get_clock().now().to_msg()
        ts.header.frame_id = "base_link"  # important pour RViz
        ts.twist = twist

        self.cmd_vel_stamped_pub.publish(ts)


def main():
    rclpy.init()
    node = RobotController()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
