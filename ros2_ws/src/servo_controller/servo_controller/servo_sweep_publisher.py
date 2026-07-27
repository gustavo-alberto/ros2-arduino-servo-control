#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt16

class ServoSweepPublisher(Node):
    def __init__(self):
        super().__init__('servo_sweep_publisher')
        self.publisher_ = self.create_publisher(UInt16, 'servo_angle', 10)

        self.angle = 0
        self.direction = 1  # 1 = increasing, -1 = decreasing
        self.step = 5        # degrees per step
        self.timer_period = 0.1  # seconds between steps

        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        self.get_logger().info('Servo Sweep Publisher started.')

    def timer_callback(self):
        msg = UInt16()
        msg.data = self.angle
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing angle: {self.angle}')

        # Update the angle for the next step
        self.angle += self.step * self.direction

        # Reverse direction when limits are reached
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
