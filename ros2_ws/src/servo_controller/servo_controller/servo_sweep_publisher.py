#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt16

class ServoSweepPublisher(Node):
    def __init__(self):
        super().__init__('servo_sweep_publisher')
        self.publisher_ = self.create_publisher(UInt16, 'servo_angle', 10)

        self.angle = 0
        self.direction = 1  # 1 = subindo, -1 = descendo
        self.step = 5        # graus por passo
        self.timer_period = 0.1  # segundos entre passos

        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        self.get_logger().info('Servo Sweep Publisher iniciado.')

    def timer_callback(self):
        msg = UInt16()
        msg.data = self.angle
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publicando ângulo: {self.angle}')

        # Atualiza o ângulo para o próximo passo
        self.angle += self.step * self.direction

        # Inverte a direção ao atingir os limites
        if self.angle >= 180:
            self.angle = 180
            self.direction = -1
        elif self.angle <= 0:
            self.angle = 0
            self.direction = 1

def main(args=None):
    rclpy.init(args=args)
    node = ServoSweepPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

