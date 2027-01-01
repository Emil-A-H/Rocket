#!/usr/bin/env python3
"""Show the wheel speeds the motor program calculates from /cmd_vel.

Runs on the laptop. It uses the real calculation in odrive_can_test.py, but the
connection to the motors is replaced, so nothing can move. It publishes nothing.

  python3 ~/Rocket/tools/wheel_speeds.py

Stop with Ctrl+C. + is forward and - is backward, in wheel turns per second.
"""
import struct
import sys
from pathlib import Path

import can
import rclpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/rocket/nodes'))
import odrive_can_test as driver  # noqa: E402

motor = dict.fromkeys(driver.NODE_IDS.values(), 0.0)


class FakeBus:
    """Stands in for the CAN bus: remembers the speeds, sends nothing."""

    def send(self, msg):
        if msg.arbitration_id & 0x1F == driver.CMD_SET_INPUT_VEL:
            motor[msg.arbitration_id >> 5] = struct.unpack('<f', bytes(msg.data[:4]))[0]

    def shutdown(self):
        pass


class WheelSpeeds(driver.ODriveCanTest):
    def __init__(self):
        self.twist, self.shown = (0.0, 0.0, 0.0), None
        super().__init__()
        self.create_timer(0.25, self.show)

    def joy_cb(self, msg):
        pass    # the docking pin buttons do nothing here

    def cmd_vel_cb(self, msg):
        self.twist = (msg.linear.x, msg.linear.y, msg.angular.z)
        super().cmd_vel_cb(msg)

    def _watchdog_cb(self):
        super()._watchdog_cb()
        if self._wd_stopped:
            self.twist = (0.0, 0.0, 0.0)

    def show(self):
        # Undo the gear ratio and the mirrored motors to get wheel turns.
        wheels = [motor[driver.NODE_IDS[n]] * driver.INVERT[n] / driver.GEAR_RATIO
                  for n in ('FL', 'FR', 'RL', 'RR')]
        line = ' '.join(f'{v + 0.0:+8.2f}' for v in (*self.twist, *wheels))
        if line != self.shown:    # print only when something changes
            self.shown = line
            print(line, flush=True)


can.interface.Bus = lambda *args, **kwargs: FakeBus()
can.Notifier = lambda *args, **kwargs: None

rclpy.init(args=['--ros-args', '--log-level', 'warn', '-r', '__node:=wheel_speeds'])
print('Calculation only: no motors are connected to this program.')
print(' forward     left     turn |  FL       FR       RL       RR   (wheel turns/s)')
node = WheelSpeeds()
try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    node.destroy_node()
    rclpy.try_shutdown()
