# rocket_laser_merger

Merges the robot's two laser scans into one, like the students' `dual_laser_merger`, and also corrects the distances. On this robot the front scanner measures too short and the rear one too long, and the error grows with distance.

It runs next to the original merger. It does not replace it, and it does not start any motors.

## Start

Start both scanners and both filters first. Then:

```bash
ros2 launch rocket_laser_merger merger.launch.py
```

| Topic | Contents |
|---|---|
| `/merged_corrected` | The merged scan |
| `/scan_front_corrected`, `/scan_rear_corrected` | Each scan after correction, for checking in RViz |

To use it instead of the original merger, stop that one and add `merged_topic:=/merged`.

Launch arguments:

| Argument | Default | Meaning |
|---|---|---|
| `merged_topic` | `/merged_corrected` | Where the merged scan is published. The point cloud gets the same name plus `_cloud` |
| `publish_tf` | `true` | Publish where the scanners sit on the robot |

## How it works

About 12 times a second:

1. **Pair.** Picks a front and a rear scan that are close in time. The scanners are not synchronised. In the recording from 2026-12-30, the pairs were about 20 ms apart, and at most 40 ms. If one scan is missing, nothing is published.
2. **Correct.** Adjusts every distance, with separate settings for each scanner. This step is new. The corrected scans are also published.
3. **Place.** Turns each distance `r` at angle `a` into a point: `x = r * cos(a)`, `y = r * sin(a)`.
4. **Move.** Uses TF to move the rear points into `laser_frame_front`. The rear scanner is 0.344 m away and points the opposite way, so `x_front = 0.344 - x_rear` and `y_front = -y_rear`.
5. **Join.** Puts all points in one point cloud with the newest time stamp, and publishes it.
6. **Redraw.** Divides the circle into 1805 slots of 0.2 degrees. Each slot gets the nearest point in that direction. Empty slots become infinity.

Good to know:

- The merged scan is seen from the front scanner. Something only the rear scanner can see may be hidden behind a nearer point.
- Both scans are treated as taken at the same moment. At 0.4 m/s, a difference of 20 ms gives an error of 0.8 cm.
- The laser filters run before the merger and remove the robot itself and everything under 0.2 m or over 5 m.

## Correction

```text
corrected = scale * r / (1 + curve * r)
```

- **`curve`** corrects an error that grows quickly with distance. The scanner measures distance by looking at a laser dot from a slightly different angle. Far away this angle hardly changes, so a small error inside the scanner becomes a large one in metres. It adds a fixed amount to `1/r`, and `curve` removes it.
- **`scale`** corrects an error of a fixed percentage. It is 1.0, because `curve` alone fitted the data best.

| Scanner | `scale` | `curve` | Change at 1 m | At 2 m | At 4 m | At 5 m |
|---|---|---|---|---|---|---|
| Front (laser 1) | 1.0 | -0.0046 | +0.5 cm | +1.9 cm | +7.5 cm | +11.8 cm |
| Rear (laser 2) | 1.0 | 0.0031 | -0.3 cm | -1.2 cm | -4.9 cm | -7.6 cm |

Change the numbers in `config/merger.yaml`. `scale: 1.0` and `curve: 0.0` turn the correction off.

To try values while the merger is running, first allow changes, then set a value. For example:

```bash
ros2 param set /rocket_laser_merger enable_calibration true
ros2 param set /rocket_laser_merger laser_1_range_curve -- -0.0050
```

Values changed this way are lost when the merger stops.

The values come from tape measurements at 1.2, 2.4 and 4.1 m and a recording of both scans on 2026-12-30. They belong to these two scanners. Measure again if a scanner is replaced.

Check the result with a tape measure:

```bash
python3 ~/Rocket/tools/wall_distance.py left 4.08 4.08 corrected
```

## Differences from the students' merger

| | `dual_laser_merger` | `rocket_laser_merger` |
|---|---|---|
| Distance correction | None | `scale` and `curve` for each scanner |
| Merged scan | `/merged` | `/merged_corrected`, or your choice |
| Corrected single scans | No | Yes |
| Settings | Inside the launch file | `config/merger.yaml` |
| RViz | Tries to open it, which fails over SSH | Does not open it |
| Pairing, moving and joining | Same | Same |

## Test results

Tested on the laptop with a 15-second recording from the robot. **Not tested on the robot.**

| | Before | After |
|---|---|---|
| Front scanner error at 4.08 m | -8.1 cm | -0.6 cm |
| Rear scanner error at 4.08 m | +3.7 cm | -1.5 cm |
| Gap between the scanners at 4 to 5 m | 13.8 cm | 1.4 cm |

With the correction off, all 131 merged scans were exactly equal to the original merger's. The 4.08 m distance was also used to find the values, so a new distance, for example 3 m, is a fairer check.

## Origin

Based on the students' modified copy of [dual_laser_merger](https://github.com/pradyum/dual_laser_merger) by pradyum, Apache License 2.0. Changes:

- Distance correction for each scanner, and topics with the corrected scans.
- New package, node and namespace names, so both versions can be installed.
- Fixed a loop in the average filter that read one value past the end. The filter is off by default.
