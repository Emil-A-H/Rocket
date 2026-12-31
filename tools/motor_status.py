#!/usr/bin/env python3
"""Show the status of the four motor controllers (ODrives), once per second.

It only listens on the CAN bus. It never sends anything, so it cannot switch
the motors on or off. It runs on the robot, but nothing has to be copied there.
Start it from the laptop:

  ssh rocket@192.168.8.221 python3 -u - < ~/Rocket/tools/motor_status.py

Stop with Ctrl+C. It also stops by itself after 10 minutes.
"""
import struct
import time

import can

WHEELS = {61: 'FL', 60: 'FR', 58: 'RL', 59: 'RR'}   # front/rear, left/right
HEARTBEAT, BUS_VOLTAGE = 0x01, 0x17

bus = can.interface.Bus(channel='can0', interface='socketcan')
seen, volts = {}, {}
start = shown = time.time()
print('Listening. "off" = answers, motor off. "ON" = motor on. "NO ANSWER" = no power or no connection.')
try:
    while time.time() - start < 600:
        msg = bus.recv(0.1)
        now = time.time()
        if msg and not msg.is_error_frame:
            node, cmd = msg.arbitration_id >> 5, msg.arbitration_id & 0x1F
            if node in WHEELS and cmd == HEARTBEAT and len(msg.data) >= 5:
                seen[node] = (now, struct.unpack('<I', bytes(msg.data[:4]))[0], msg.data[4])
            elif node in WHEELS and cmd == BUS_VOLTAGE and len(msg.data) >= 8:
                volts[node] = (now, struct.unpack('<f', bytes(msg.data[:4]))[0])
        if now - shown >= 1:
            shown, parts = now, []
            for node, name in WHEELS.items():
                if node not in seen or now - seen[node][0] > 0.5:
                    parts.append(f'{name}: NO ANSWER')
                    continue
                _, error, state = seen[node]
                text = {1: 'off', 8: 'ON'}.get(state, f'state {state}')
                if error:
                    text += f' error 0x{error:X}'
                if node in volts and now - volts[node][0] < 1:
                    text += f' {volts[node][1]:.1f} V'
                parts.append(f'{name}: {text}')
            print(time.strftime('%H:%M:%S'), ' | '.join(parts), flush=True)
except KeyboardInterrupt:
    pass
finally:
    bus.shutdown()
