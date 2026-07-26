#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt16
import serial

class ServoSerialNode(Node):
    def __init__(self):
        super().__init__('servo_serial_node')

        # Configure serial connection (update '/dev/ttyACM0' to match your system)
        # You can check your port by running `ls /dev/tty*`
        self.serial_port = serial.Serial('/dev/ttyACM0', 115200, timeout=1)

        # Subscribe to the 'servo_angle' topic
        self.subscription = self.create_subscription(
            UInt16,
            'servo_angle',
            self.listener_callback,
            10)
        self.get_logger().info('ROS2 to Arduino Servo Serial Node Started.')

    def listener_callback(self, msg):
        angle = msg.data
        if 0 <= angle <= 180:
            # Format and send angle string over serial (e.g., "90\n")
            command = f"{angle}\n"
            self.serial_port.write(command.encode('utf-8'))
            self.get_logger().info(f'Sent angle to Arduino: {angle}')
        else:
            self.get_logger().warn(f'Invalid angle ignored: {angle}')

    def destroy_node(self):
        self.serial_port.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = ServoSerialNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

