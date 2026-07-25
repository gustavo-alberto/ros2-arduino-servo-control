# ros2-arduino-servo-control

A ROS 2 + Arduino UNO example project for controlling an SG90 servo motor via serial communication. Includes a ROS 2 node, Arduino firmware, and step-by-step setup instructions.

![Project overview placeholder](docs/images/overview.png)

<!-- Placeholder: add a photo of the full setup (laptop + Arduino + servo) -->

## Overview

This project demonstrates how to control an SG90 servo motor connected to an Arduino UNO from a ROS 2 node running on a Linux computer. It covers:

- Setting up the ROS 2 workspace
- Creating and configuring the ROS 2 package
- Writing the Arduino firmware
- Writing the ROS 2 node that sends servo angle commands over serial
- Building, running, and testing the system

**Demo video:** [Insert video link here]

---

## Table of Contents

1. [Requirements](#requirements)
2. [Hardware Setup](#hardware-setup)
3. [Arduino Firmware](#arduino-firmware)
4. [ROS 2 Installation](#ros-2-installation)
5. [Creating the ROS 2 Workspace](#creating-the-ros-2-workspace)
6. [Creating the Package](#creating-the-package)
7. [The ROS 2 Node](#the-ros-2-node)
8. [Building the Workspace](#building-the-workspace)
9. [Running the Project](#running-the-project)
10. [Troubleshooting: Arduino Serial Permissions](#troubleshooting-arduino-serial-permissions)
11. [Quick Summary](#quick-summary)

---

## Requirements

- Ubuntu 24.04
- ROS 2 Jazzy Jalisco
- Arduino UNO
- SG90 servo motor
- Arduino IDE (or your preferred method of flashing firmware)
- Python 3 with `pyserial` installed (`pip install pyserial`)

---

## Hardware Setup

**Arduino UNO + SG90 Servo**
<img width="1530" height="691" alt="wiring" src="https://github.com/user-attachments/assets/1426f779-edfa-44b6-85fd-0fd72dc02bb1" />
<img width="1280" height="720" alt="hardware-wiring" src="https://github.com/user-attachments/assets/14ac4be0-aa62-4ae3-a9ab-c11e59404b32" />



<!-- Placeholder: add a wiring diagram or photo of the connections -->

For this simple, low-load demonstration, the servo is powered directly from the Arduino's pins:

- Servo signal wire → Arduino pin 9
- Servo power (red) → Arduino 5V
- Servo ground (brown/black) → Arduino GND

> **Note:** If you plan to drive more than one servo, or a higher-torque motor, use an external power supply/module for the servo instead of powering it from the Arduino. Driving multiple servos directly from the Arduino's regulator can damage the board.

---

## Arduino Firmware

Flash the following sketch to the Arduino UNO. It reads an angle value (0–180) sent over serial and moves the servo accordingly.

```cpp
#include <Servo.h> // Include standard servo library

Servo myServo;
const int servoPin = 9;

void setup() {
  Serial.begin(115200); // High baud rate for responsive communication
  myServo.attach(servoPin);
  myServo.write(90); // Start at a safe middle position
}

void loop() {
  if (Serial.available() > 0) {
    // Read the string until a newline character is received
    String inputString = Serial.readStringUntil('\n');
    int angle = inputString.toInt();

    // Constrain the angle to safe servo boundaries
    if (angle >= 0 && angle <= 180) {
      myServo.write(angle);
    }
  }
}
```

---

## ROS 2 Installation

Before anything else, make sure ROS 2 is installed and configured on your machine. This project uses **ROS 2 Jazzy Jalisco**, which requires **Ubuntu 24.04**.

You can follow the official installation guide:
https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html

Alternatively, there's an automated installer script available here:
https://github.com/gustavo-alberto/ros2-jazzy-installer

This is recommended mainly for a freshly installed system. If you run it on a personal machine that already has other software and configurations in place, use it at your own risk — the updates required to install ROS 2 could potentially affect existing packages.

---

## Creating the ROS 2 Workspace

Before writing any code, we need a bit of organization. Nodes live inside packages, and packages live inside a **ROS 2 workspace**.

A workspace is simply a folder structure where you create and build your packages — your entire ROS 2 application lives inside it.

### 1. Create the workspace directory

```bash
mkdir -p ~/ros2-projects/ros2-arduino-servo-control/src
```

### 2. Build the (empty) workspace

`colcon` is the build system used in ROS 2. Run it from the workspace root:

```bash
cd ~/ros2-projects/ros2-arduino-servo-control/
colcon build
```

Even with no packages yet, this creates three new directories:

```bash
$ ls
build install log src
```

- **build** — intermediate build files
- **log** — build logs
- **install** — where your nodes end up after building; this is the most important one for running things later

> **Important:** Always run `colcon build` from the workspace root, never from inside `src` or a package directory. If you do it by mistake, just delete the `build`, `install`, and `log` folders that were created in the wrong place, then rebuild from the workspace root.

### 3. Source the workspace

Every time you build the workspace, you need to source it so your terminal session picks up the changes:

```bash
source ~/ros2-projects/ros2-arduino-servo-control/install/setup.bash
```

To avoid doing this manually every time, add it to your `.bashrc`, right after the line that sources the global ROS 2 installation (order matters):

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2-projects/ros2-arduino-servo-control/install/setup.bash
```

Save `.bashrc` and open a new terminal — both the global ROS 2 install and your workspace will now be sourced automatically.

---

## Creating the Package

All packages are created inside the `src` directory of the workspace.

```bash
cd ~/ros2-projects/ros2-arduino-servo-control/src/
ros2 pkg create servo_controller --build-type ament_python --dependencies rclpy
```

This creates a Python package named `servo_controller`, using the `ament_python` build type, with `rclpy` (the ROS 2 Python client library) as a dependency.

---

## The ROS 2 Node

Inside the `servo_controller` package, create the node script `servo_controller_node.py`. This node subscribes to a `servo_angle` topic and forwards the received angle to the Arduino over serial.

```python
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
```

Make the file executable:

```bash
chmod +x ~/ros2-projects/ros2-arduino-servo-control/src/servo_controller/servo_controller/servo_controller_node.py
```

### Registering the executable

Python is interpreted, so technically the script could just be run directly — but to use `ros2 run` (and later, launch files), the node needs to be installed as part of the workspace build.

Open `setup.py` inside the `servo_controller` package and locate `entry_points` → `console_scripts`. Add an entry mapping an executable name to the node's `main` function:

```python
entry_points={
    'console_scripts': [
        "servo_serial_node = servo_controller.servo_controller_node:main"
    ],
},
```

The syntax is:

```
<executable_name> = <package_name>.<file_name>:<function_name>
```

---

## Building the Workspace

From the workspace root, build the package:

```bash
cd ~/ros2-projects/ros2-arduino-servo-control/
colcon build
```

This installs the executable inside the `install` directory.

---

## Running the Project

Make sure your environment is sourced:

```bash
source ~/.bashrc
```

**Terminal 1 — run the node:**

```bash
ros2 run servo_controller servo_serial_node
```

**Terminal 2 — publish an angle:**

```bash
ros2 topic pub --once /servo_angle std_msgs/msg/UInt16 "{data: 45}"
```

The servo should move to the published angle.

![Demo GIF or screenshot placeholder](docs/images/demo.gif)

<!-- Placeholder: add a screenshot or GIF of the node running and the servo moving -->

---

## Troubleshooting: Arduino Serial Permissions

If the node can't open `/dev/ttyACM0`, it's usually a permissions issue. As a quick (but not ideal) workaround:

1. Grant world read/write permission on the serial device:
   ```bash
   sudo chmod 666 /dev/ttyACM0
   ```
2. Some setups also require the Arduino IDE's Serial Monitor to be opened once after plugging in the board.

> **Note:** These are workarounds, not a proper fix — permissions reset every time the USB device is reconnected, and requiring the Serial Monitor to be open is not a sustainable setup. A more permanent solution is to add a `udev` rule granting your user persistent access to the Arduino's serial device.

---

## Quick Summary

1. Create the workspace and `src` directory
2. `colcon build`
3. Source the workspace in `.bashrc`
4. Create the package (`servo_controller`)
5. Create the node file (`servo_controller_node.py`) inside the package
6. Make the node file executable (`chmod +x`)
7. Register the executable in `setup.py` (`servo_serial_node`)
8. Run `colcon build` again
9. Fix Arduino serial permissions (`/dev/ttyACM0`)
10. Run the node in one terminal, publish angles from another

---

## License

<!-- Add your license here, e.g. MIT -->
