#!/usr/bin/env python3
"""Compare the laser scanners with a tape measure.

Listens to /scan_front_raw and /scan_rear_raw for 5 seconds, finds a flat wall
or board near the tape distance, and prints the distance each scanner measures.
It only listens. It never moves the robot.

Usage:
  python3 tools/wall_distance.py SIDE FRONT_TAPE REAR_TAPE [corrected]

  SIDE        side of the robot the wall is on: left, right, front or back
  FRONT_TAPE  tape distance in metres, middle of the front scanner to the wall
  REAR_TAPE   tape distance in metres, middle of the rear scanner to the wall

  corrected   add this word to test the corrected scans from rocket_laser_merger

Each result is added to measurements/wall_distance.csv, or to
measurements/wall_distance_corrected.csv for corrected scans.
"""
import csv
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

SIDES = {'front': 0.0, 'left': 90.0, 'back': 180.0, 'right': -90.0}
# How each scanner is turned on the robot, from the laser merger's launch file.
SCANNERS = {'front': 180.0, 'rear': 0.0}
SECONDS = 5.0
HALF_WIDTH = 0.6     # look this far to each side of the scanner, metres
MIN_POINTS = 8


def median_scan(scans):
    last = scans[-1]
    r = np.array([s.ranges for s in scans if len(s.ranges) == len(last.ranges)], float)
    r[~np.isfinite(r) | (r < last.range_min) | (r > last.range_max)] = np.nan
    good = np.isfinite(r).mean(axis=0) > 0.5
    angles = last.angle_min + np.arange(r.shape[1]) * last.angle_increment
    return angles[good], np.nanmedian(r[:, good], axis=0)


def wall(scans, scanner_deg, side_deg, tape):
    """Return (distance, points, roughness, tilt in degrees), or None."""
    angles, r = median_scan(scans)
    a = angles + math.radians(scanner_deg - side_deg)
    depth, across = r * np.cos(a), r * np.sin(a)
    margin = max(0.25, 0.12 * tape)
    use = (np.abs(depth - tape) < margin) & (np.abs(across) < HALF_WIDTH)
    depth, across = depth[use], across[use]
    if len(depth) < MIN_POINTS:
        return None
    # Try every pair of points and keep the line that most points agree with.
    tol = 0.015 + 0.006 * tape
    best = None
    for i in range(len(depth)):
        for j in range(i + 1, len(depth)):
            if abs(across[j] - across[i]) < 0.15:
                continue
            slope = (depth[j] - depth[i]) / (across[j] - across[i])
            if abs(slope) > math.tan(math.radians(15)):
                continue
            on = np.abs(depth - depth[i] - slope * (across - across[i])) < tol
            if best is None or on.sum() > best.sum():
                best = on
    if best is None or best.sum() < MIN_POINTS:
        return None
    slope, offset = np.polyfit(across[best], depth[best], 1)
    rough = np.std(depth[best] - slope * across[best] - offset)
    return (offset / math.hypot(1, slope), int(best.sum()), rough,
            math.degrees(math.atan(slope)))


def main():
    try:
        side, tapes = sys.argv[1], [float(x.replace(',', '.')) for x in sys.argv[2:4]]
        side_deg = SIDES[side]
        corrected = sys.argv[4:] == ['corrected']
        if len(sys.argv) != 4 + corrected or not all(0.3 <= t <= 12 for t in tapes):
            raise ValueError
    except (IndexError, KeyError, ValueError):
        print(__doc__)
        return 1

    rclpy.init()
    node = rclpy.create_node('wall_distance')
    scans = {name: [] for name in SCANNERS}
    for name in SCANNERS:
        node.create_subscription(LaserScan, f'/scan_{name}_{"corrected" if corrected else "raw"}', scans[name].append,
                                 qos_profile_sensor_data)
    print(f'Listening for {SECONDS:.0f} seconds. Stand clear of the wall...')
    end = time.time() + SECONDS
    while time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.1)
    node.destroy_node()
    rclpy.shutdown()

    out = Path(__file__).resolve().parent.parent / 'measurements' / (
        'wall_distance_corrected.csv' if corrected else 'wall_distance.csv')
    rows = []
    print(f'\n{"Scanner":8} {"Tape":>8} {"Scanner":>9} {"Error":>9}   Points  Tilt')
    for name, tape in zip(SCANNERS, tapes):
        if not scans[name]:
            print(f'{name:8} no data. Is this scanner running?')
            continue
        found = wall(scans[name], SCANNERS[name], side_deg, tape)
        if found is None:
            print(f'{name:8} no wall found near {tape:.2f} m on the {side} side')
            continue
        dist, points, rough, tilt = found
        print(f'{name:8} {tape:6.3f} m {dist:7.3f} m {100 * (dist - tape):+6.1f} cm   {points:5}  {tilt:+.1f} deg')
        rows.append([datetime.now().isoformat(timespec='seconds'), side, name, f'{tape:.3f}',
                     f'{dist:.3f}', f'{100 * (dist - tape):.1f}', points, f'{100 * rough:.1f}',
                     f'{tilt:.1f}'])
    if rows:
        out.parent.mkdir(exist_ok=True)
        new = not out.exists()
        with out.open('a', newline='') as f:
            w = csv.writer(f)
            if new:
                w.writerow(['time', 'side', 'scanner', 'tape_m', 'scanner_m', 'error_cm',
                            'points', 'roughness_cm', 'tilt_deg'])
            w.writerows(rows)
        print(f'\nSaved to {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
