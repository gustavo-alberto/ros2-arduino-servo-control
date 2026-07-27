
# ros2-arduino-servo-control

A ROS 2 + Arduino UNO example project for controlling an SG90 servo motor via serial communication. Includes ROS 2 nodes, Arduino firmware, and step-by-step documentation of how it all fits together.

<img width="600" height="338" alt="output" src="https://github.com/user-attachments/assets/05dff208-8dcf-41a4-8b65-49cdd6a412a6" />

## Overview

This project demonstrates how to control an SG90 servo motor connected to an Arduino UNO from a ROS 2 node running on a Linux computer. The repository ships the full ROS 2 workspace, already built, with three ways to command the servo:

- **Manual command** — publish a single angle to a topic by hand, useful for testing.
- **Sweep** — a node that sweeps the servo back and forth between 0° and 180° on its own.
- **Teleop** — a node that lets you drive the servo live from the keyboard.

All three work the same way under the hood: a publisher node sends an angle on the `servo_angle` topic, and a single bridge node (`servo_serial_node`) subscribes to that topic and forwards the value to the Arduino over serial.

```
servo_sweep_publisher  ─┐
                         ├──▶  servo_angle (topic)  ──▶  servo_serial_node  ──▶  Arduino (serial)  ──▶  Servo
servo_teleop_publisher ─┘
      ros2 topic pub  ──┘
```

This README covers both **how to run the project** and **how it's built**, so you can use it as-is or as a reference for wiring up your own ROS 2 ↔ Arduino serial project.

---

## Table of Contents

1. [Requirements](#requirements)
2. [Hardware Setup](#hardware-setup)
3. [Arduino Firmware](#arduino-firmware)
4. [ROS 2 Installation](#ros-2-installation)
5. [Project Structure](#project-structure)
6. [Building the Workspace](#building-the-workspace)
7. [The ROS 2 Nodes](#the-ros-2-nodes)
8. [Running the Project](#running-the-project)
9. [Troubleshooting: Arduino Serial Permissions](#troubleshooting-arduino-serial-permissions)
10. [Quick Summary](#quick-summary)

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

<img width="765" height="345" alt="wiring" src="https://github.com/user-attachments/assets/1426f779-edfa-44b6-85fd-0fd72dc02bb1" />
<img width="640" height="360" alt="hardware-wiring" src="https://github.com/user-attachments/assets/14ac4be0-aa62-4ae3-a9ab-c11e59404b32" />

For this simple, low-load demonstration, the servo is powered directly from the Arduino's pins:

- Servo signal wire → Arduino pin 9
- Servo power (red) → Arduino 5V
- Servo ground (brown/black) → Arduino GND

> **Note:** If you plan to drive more than one servo, or a higher-torque motor, use an external power supply/module for the servo instead of powering it from the Arduino. Driving multiple servos directly from the Arduino's regulator can damage the board.

---

## Arduino Firmware

The firmware lives at [`firmware/servo_controller/servo_controller.ino`](firmware/servo_controller/servo_controller.ino). Flash it to the Arduino UNO with the Arduino IDE (or your preferred toolchain). It reads an angle value (0–180) sent over serial and moves the servo accordingly:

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

## Project Structure

Nodes live inside packages, and packages live inside a **ROS 2 workspace**. This repository already contains a complete workspace, ready to build:

```
ros2-arduino-servo-control/
├── firmware/
│   └── servo_controller/
│       └── servo_controller.ino        # Arduino firmware
└── ros2_ws/
    └── src/
        └── servo_controller/           # ROS 2 package (ament_python)
            ├── package.xml
            ├── setup.py                 # registers the 3 executables below
            └── servo_controller/
                ├── servo_controller_node.py     # ROS2 <-> Arduino serial bridge
                ├── servo_sweep_publisher.py     # automatic sweep publisher
                └── servo_teleop_publisher.py    # keyboard teleop publisher
```

The package was originally scaffolded with:

```bash
ros2 pkg create servo_controller --build-type ament_python --dependencies rclpy
```

You don't need to run that yourself — it's here only for context on how the package came to be, in case you want to add your own nodes following the same structure.

---

## Building the Workspace

`colcon` is the build system used in ROS 2. From the workspace root:

```bash
cd ~/path/to/ros2-arduino-servo-control/ros2_ws/
colcon build
```

This creates three new directories: `build`, `install`, and `log`.

- **build** — intermediate build files
- **log** — build logs
- **install** — where the executables end up after building; this is the one you source

> **Important:** Always run `colcon build` from the workspace root (`ros2_ws/`), never from inside `src` or a package directory. If you do it by mistake, delete the `build`, `install`, and `log` folders that were created in the wrong place, then rebuild from the workspace root.

### Sourcing the workspace

Every time you build the workspace, you need to source it so your terminal session picks up the changes:

```bash
source ~/path/to/ros2-arduino-servo-control/ros2_ws/install/setup.bash
```

To avoid doing this manually every time, add it to your `.bashrc`, right after the line that sources the global ROS 2 installation (order matters):

```bash
source /opt/ros/jazzy/setup.bash
source ~/path/to/ros2-arduino-servo-control/ros2_ws/install/setup.bash
```

Save `.bashrc` and open a new terminal — both the global ROS 2 install and your workspace will now be sourced automatically.

---

## The ROS 2 Nodes

All three nodes are registered as executables in [`setup.py`](ros2_ws/src/servo_controller/setup.py):

```python
entry_points={
    'console_scripts': [
        "servo_serial_node = servo_controller.servo_controller_node:main",
        "servo_sweep_publisher = servo_controller.servo_sweep_publisher:main",
        "servo_teleop_publisher = servo_controller.servo_teleop_publisher:main",
    ],
},
```

### `servo_serial_node` — the serial bridge

[`servo_controller_node.py`](ros2_ws/src/servo_controller/servo_controller/servo_controller_node.py) subscribes to the `servo_angle` topic (`std_msgs/UInt16`) and forwards every angle it receives to the Arduino over serial. This node must always be running — it's the only one that actually talks to the hardware.

```python
class ServoSerialNode(Node):
    def __init__(self):
        super().__init__('servo_serial_node')

        # Configure serial connection (update '/dev/ttyACM0' to match your system)
        # You can check your port by running `ls /dev/tty*`
        self.serial_port = serial.Serial('/dev/ttyACM0', 115200, timeout=1)

        self.subscription = self.create_subscription(
            UInt16, 'servo_angle', self.listener_callback, 10)

    def listener_callback(self, msg):
        angle = msg.data
        if 0 <= angle <= 180:
            command = f"{angle}\n"
            self.serial_port.write(command.encode('utf-8'))
```

### `servo_sweep_publisher` — automatic sweep

[`servo_sweep_publisher.py`](ros2_ws/src/servo_controller/servo_controller/servo_sweep_publisher.py) publishes an angle on a timer, stepping 5° every 0.1s and reversing direction whenever it hits 0° or 180° — a simple back-and-forth sweep with no input needed:

```python
def timer_callback(self):
    msg = UInt16()
    msg.data = self.angle
    self.publisher_.publish(msg)

    self.angle += self.step * self.direction

    if self.angle >= 180:
        self.angle = 180
        self.direction = -1
    elif self.angle <= 0:
        self.angle = 0
        self.direction = 1
```

### `servo_teleop_publisher` — keyboard teleop

[`servo_teleop_publisher.py`](ros2_ws/src/servo_controller/servo_controller/servo_teleop_publisher.py) reads single keypresses from the terminal in raw mode (via `termios`/`tty`, no need to press Enter) and publishes an updated angle on each keystroke:

- `a` → decrease angle by 5°
- `d` → increase angle by 5°
- `q` → quit

```python
if key == 'a':
    node.angle = max(0, node.angle - node.step)
    node.publish_angle()
elif key == 'd':
    node.angle = min(180, node.angle + node.step)
    node.publish_angle()
elif key == 'q':
    break
```

The servo starts centered at 90° when the node launches.

---

## Running the Project

Make sure your environment is sourced:

```bash
source ~/.bashrc
```

**Terminal 1 — always run the serial bridge:**

```bash
ros2 run servo_controller servo_serial_node
```

**Terminal 2 — pick one:**

Automatic sweep:

```bash
ros2 run servo_controller servo_sweep_publisher
```

Keyboard teleop:

```bash
ros2 run servo_controller servo_teleop_publisher
```

Manual one-off command (useful for a quick test without any publisher node):

```bash
ros2 topic pub --once /servo_angle std_msgs/msg/UInt16 "{data: 45}"
```

The servo should move to the published angle.

---

## Troubleshooting: Arduino Serial Permissions

If `servo_serial_node` can't open `/dev/ttyACM0`, it's usually a permissions issue. As a quick (but not ideal) workaround:

1. Grant world read/write permission on the serial device:
   ```bash
   sudo chmod 666 /dev/ttyACM0
   ```
2. Some setups also require the Arduino IDE's Serial Monitor to be opened once after plugging in the board.

> **Note:** These are workarounds, not a proper fix — permissions reset every time the USB device is reconnected, and requiring the Serial Monitor to be open is not a sustainable setup. A more permanent solution is to add a `udev` rule granting your user persistent access to the Arduino's serial device.

---

## Quick Summary

1. Flash `firmware/servo_controller/servo_controller.ino` to the Arduino
2. `cd ros2_ws && colcon build`
3. Source the workspace (`ros2_ws/install/setup.bash`), ideally from `.bashrc`
4. Fix Arduino serial permissions if needed (`/dev/ttyACM0`)
5. Terminal 1: `ros2 run servo_controller servo_serial_node`
6. Terminal 2: `servo_sweep_publisher`, `servo_teleop_publisher`, or a manual `ros2 topic pub`

---

## License

MIT License — see [LICENSE](LICENSE).
