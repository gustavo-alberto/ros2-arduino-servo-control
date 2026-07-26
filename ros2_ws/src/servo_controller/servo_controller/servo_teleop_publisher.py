#!/usr/bin/env python3

import sys
import termios
import tty

import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt16


def get_key(settings):
    tty.setraw(sys.stdin.fileno())
    key = sys.stdin.read(1)
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key


class ServoTeleopPublisher(Node):
    def __init__(self):
        super().__init__('servo_teleop_publisher')
        self.publisher_ = self.create_publisher(UInt16, 'servo_angle', 10)

        self.angle = 90  # posição inicial (meio do curso)
        self.step = 5     # graus por tecla pressionada

        self.get_logger().info(
            'Servo Teleop iniciado. Use "a" (diminuir), "d" (aumentar), "q" (sair).'
        )

    def publish_angle(self):
        msg = UInt16()
        msg.data = self.angle
        self.publisher_.publish(msg)
        self.get_logger().info(f'Ângulo publicado: {self.angle}')


def main(args=None):
    rclpy.init(args=args)
    node = ServoTeleopPublisher()

    settings = termios.tcgetattr(sys.stdin)

    try:
        node.publish_angle()  # publica o ângulo inicial

        while rclpy.ok():
            key = get_key(settings)

            if key == 'a':
                node.angle = max(0, node.angle - node.step)
                node.publish_angle()
            elif key == 'd':
                node.angle = min(180, node.angle + node.step)
                node.publish_angle()
            elif key == 'q':
                break

    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

