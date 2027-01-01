# Project log

Newest entry first. Copy this template for each new entry:

```
## YYYY-MM-DD: short title
**Done:**
**Tested:**
**Not tested:**
**Decisions:**
**Next:**
```

---

## 2027-01-01: Laser scanner power looked up

**Found**
- Thesis page 78: when the scanners start to spin, they can overload the USB hub and make the voltage dip. This restarted the router. The students suggest a power board with 24 V, 12 V and 5 V. They do not say how the router is powered now, and the parts list has only a 24 V and a 12 V converter.
- RPLidar A2M12 datasheet, per scanner: 4.9 to 5.2 V, ripple at most 50 mV, 450 to 600 mA running, up to 1500 mA starting, short peak of 2500 mA.

**Idea from Emil, not decided:** power both scanners from their own 5 V converter instead of the Jetson.

**Not checked:** the rating of the router's converter, because its label is covered (Emil), and whether the scanners' adapter boards keep the two 5 V inputs apart.

**Next:** Emil discusses the power supply with Heimir. Until then, secure the scanner cables.

## 2027-01-01: Robot drives on the floor, scanner fault fixed, first map

**Done**
- Added `config/mapping.rviz` and the section "Make a map by driving" in `docs/ROBOT_SETUP.md`.

**Tested**
- The robot drives on the floor with the PS5 controller (reported by Emil).
- The RViz layout loads on the laptop and listens to `/map` and `/merged`. A normal terminal on the Jetson finds all the packages for mapping.

**Not tested**
- The real speed and unplugging the controller while driving have not been reported.

**Problem**
- First mapping try at 20:19 gave no map. The front scanner program stopped with `SL_RESULT_OPERATION_TIMEOUT` and the rear one sent nothing. The kernel log shows `cp210x ttyUSB0 ... status: -110`, as on 2026-12-29. `/odom` came at 50 Hz. The scanners had not been started earlier since the robot was switched on at 18:34.
- Restarting the robot did not fix it. At 20:33 the front scanner did not answer within 2.5 seconds, before any USB error in the kernel log. The rear one started normally, but its USB chip (`ttyUSB1`, status -110) stopped answering when the launch file was stopped at 20:34. `/merged` needs both scanners.
- New compared with 2026-12-30, when both worked: `slam.launch.py` starts both scanners and the motors at the same moment.
- The front scanner also fails alone with the motors off (20:43) and with the rear one running (20:58): `SL_RESULT_OPERATION_TIMEOUT`, although its USB adapter answers. Emil found no cable damage. The rear one starts every time, but its adapter often stops answering when the program is stopped. Once an adapter is stuck, the error is `80008004` until the robot is switched off and on.
- Serial numbers: front `A288FA89...`, rear `7BFFFA89...`.
- Emil swapped the USB ports of the two scanner adapters. The front scanner still failed, so the port was not the cause.
- Each adapter board also has a cable directly to the Jetson, probably extra power (not confirmed). After Emil swapped these two cables, both scanners worked at 21:19: front 11.7 and rear 12.7 scans per second, no USB errors since start-up. Most likely a bad contact in the front power cable or its plug. Not proven, because both cables work after the swap.

**Not tested after the fix**
- Whether the USB adapters still get stuck when the scanners are stopped.

**Odometry check (by Emil, driving forward on the floor)**
- `/merged` has data with `slam.launch.py` running. Measured 0.865 m, `/odom` showed 0.8604 m, about 0.5% less. The doubling in `odom_publisher.py` is therefore correct.
- Since `odrive_can_test.py` does not halve the speed it sends, the robot should drive at about twice the `/cmd_vel` speed. This follows from the code. The speed itself was not measured. Turning and sideways distance were not checked.

**First map**
- Emil drove the robot by hand with `slam.launch.py` and saved a map on the robot. The map's quality has not been looked at, and it has not been copied from the robot.

**Next:** Look at the map and copy it to the laptop. Read the speed in `/odom` at full stick to confirm the double speed. Fix the motor program before using automatic navigation.

## 2027-01-01: Tool to show the calculated wheel speeds

**Done**
- Added `tools/wheel_speeds.py`. It runs the calculation from `odrive_can_test.py` on the laptop with the motor connection replaced, and shows the speed of each wheel. No robot code was changed.

**Tested (on the laptop, separate ROS domain, with made-up `/cmd_vel` messages)**
- 0.1 m/s forward gives 0.25 wheel turns per second on all wheels. Left and turning left give the expected directions. When the messages stop, all wheels go to 0.

**Not tested**
- With the PS5 controller, and against the real wheels.

## 2027-01-01: PS5 controller checked on the laptop

**Tested (by Emil, USB cable, `ROS_DOMAIN_ID=77` so the robot could not receive anything)**
- Buttons and sticks on `/joy` match `config/ps5_controller.yaml`.
- `/cmd_vel` gives 0.1 m/s forward and to the left, and 0.3 rad/s when turning left. Without L1, nothing is sent. Letting go of L1 sends 0.

**Not tested**
- Bluetooth, unplugging the controller while driving, and driving the robot.

## 2026-12-31: Merger and odometry explained, possible double speed

**Done**
- Added seven pages to the design canvas "How the Rocket robot works": two about the laser merger and five about odometry, with inverse and forward kinematics. Page 5 now points to the speed question below.
- Expanded `src/rocket_laser_merger/README.md`. No code was changed.

**Tested (calculated on the laptop)**
- The equations in `odrive_can_test.py` and `odom_publisher.py` are exact opposites of each other with the robot's measurements.
- The README's commands for changing a correction value while the merger runs are accepted. No scans were running during this test.

**Found (from code and thesis, not measured)**
- **The robot may drive at twice the commanded speed.** `odom_publisher.py` multiplies the motor speed by 2, because the ODrives are set to 4 pole pairs while the motor has 2. `odrive_can_test.py` has no such factor. Either the robot is twice as fast as commanded, or the odometry shows double. If the first is right, the 0.2 m/s limit is really 0.4 m/s, and the PS5 controller's 0.1 m/s is really 0.2 m/s.
- The motor driver limits each motor on its own. Full forward speed together with full turning becomes only turning.
- If the CAN messages stop, `odom_publisher.py` keeps using the last wheel speeds.
- Equation 3.5 in the thesis multiplies by (lx + ly). It should divide, as the code does.

**Next**
1. Count wheel turns with the wheels in the air. See "First motor test" in `docs/ROBOT_SETUP.md`.
2. Test the new merger on the robot.

## 2026-12-30: New laser merger with distance correction

**Done**
- Added the package `src/rocket_laser_merger`. It is based on the students' merger and corrects the distances of each scanner. The original merger and the rest of the robot code are unchanged.
- Added the word `corrected` as an option in `tools/wall_distance.py`.
- Recorded 15 seconds of raw scans to `~/robot_backup/recordings/scans_2026-12-30_a` on the laptop.

**Tested (laptop only, with that recording)**
- With the correction off, 131 of 131 merged scans are exactly equal to the original merger's code (apt version with the robot's settings).
- With the correction on, the errors at 4.08 m went from -8.1 to -0.6 cm (front) and from +3.7 to -1.5 cm (rear). The gap between the scanners at 4 to 5 m went from 13.8 to 1.4 cm.
- This distance was also used to calculate the correction, so a new distance is needed as an independent check.

**Not tested**
- Building and running it on the robot, new distances, and mapping.

**Found**
- The emergency stops cut the power to the whole robot, including the Jetson (Emil). The Jetson does not start the motor program by itself afterwards.
- The wheel covers are missing. Without them the wheels can catch the cables inside the robot, so the robot must not drive.

**Next**
1. Build the new merger in `~/rocket_merger_ws` on the robot and compare `/merged` with `/merged_corrected`.
2. Check it at a distance that was not used before, for example 3 m.
3. 3D print and fit the wheel covers. Then do the first motor test, step 8 in `docs/ROBOT_SETUP.md`.

## 2026-12-30: Scanner distances checked with a tape measure

**Done**
- Added `tools/wall_distance.py`. It compares the raw scans with tape distances and saves them to `measurements/wall_distance.csv`. It only listens.
- Added `tools/motor_status.py`. It shows the status of the four motor controllers once per second. It only listens.

**Tested (on the robot, motors off, wall on the left side)**

| Tape | Front error | Rear error |
|---|---|---|
| 1.21 m | -2.0 cm | -0.4 cm |
| 2.42 m | -3.6 cm | +1.6 cm |
| 4.08 m | -8.3 cm | +3.6 cm |

- Ignore the rows from 11:12 in the CSV file. The tape distance was wrong.

**Found**
- The front scanner measures short and the rear is close to the tape. They differ by about 2 cm at 1.2 m, 5 cm at 2.4 m and 12 cm at 4.1 m, which agrees with the model from 2026-12-29.
- The front scanner is 1.5 to 2.0% short at all three distances. The rear is within 1%.
- Emil cleaned the scanner windows and repeated the 4.08 m measurement. The result was identical, so dirt is not the cause.
- The tape itself may be 1 to 2 cm off.

**Not tested**
- Distances beyond 4.1 m, and any correction.

**Decisions**
- Do not change TF. Wait with a distance correction until the current robot code has been tested.

**Next**
1. After the first map, decide whether to correct the front scanner's distances.
2. See the entry above.

## 2026-12-29: Laser merging and distance offset

**Tested (on the robot, motors off)**
- Emil started both scanners, both filters and the students' merger by hand. `/merged` gives about 12 messages per second.
- Compared one 8-second recording of `/scan_front_raw` and `/scan_rear_raw`. Near objects line up, but far objects do not.

**Found**
- The rear scanner measures longer than the front one, and the difference grows with distance: about 3 cm at 2 m, 12 cm at 4 m, 27 cm at 6 m and 59 cm at 9 m (from a fitted model).
- One distance curve explains most of it: points within 5 cm of the other scan went from 39% to 89%. An angle error alone gives 53%. The angle error is small, about 0.4 degrees.
- Two nodes started by hand from `laser_filters` get the same name, so rqt shows only one. Give each its own name with `-r __node:=`.

**Not tested**
- Which scanner is wrong. Check with a tape measure to a wall 3 to 5 m away.

**Next**
1. Set up a test space with a flat wall both scanners can see. Measure from the middle of each scanner to the wall with a tape measure at several distances, for example 1, 2, 3, 4 and 5 m, and compare with RViz.
2. Test both emergency stops with the motor program off, then do the first motor test with the wheels in the air. See step 8 in `docs/ROBOT_SETUP.md`.
3. Ask Heimir who owns `gr4_ws` and `Nursing-Home-Robot`, and what the emergency stops cut power to.

## 2026-12-29: Laser scanners

**Tested (on the robot, wheels lifted, motor program off)**
- Ran only the two laser scanners for about 36 seconds. Both report health OK.
- Front: 11.9 messages per second, 88% valid points. Rear: 12.2 per second, 58% valid points. Measured on the Jetson.
- The laptop received the data at the same rate over Wi-Fi. The longest gap was 0.26 s, against 0.09 s on the Jetson.
- Both stopped and nothing was left running. The rear one took about 10 seconds to close.
- Listened to the four motor controllers without sending anything. All answer, are switched off and report no errors.

**Found (from code)**
- The motor program switches motors back on by itself after a stop without an error. It also leaves them switched on when it closes.

**Problem**
- At 14:23 both scanners failed with `80008004` when Emil started them. The kernel log shows that both USB serial chips timed out (`cp210x`, status -110). The rear one first timed out at 14:15, while it was closing after the test above. One camera also disconnected and came back at 14:18. The cause is not known. A USB hub or power problem is possible.
- Shutting down the robot and switching it off and on fixed it. Emil then started both scanners from the terminal.

**Not tested**
- The laser filters, the merged scan, and whether front and rear point the right way in RViz.

**Next**
1. Test both emergency stops with the motor program off, then do the first motor test with the wheels in the air. See step 8 in `docs/ROBOT_SETUP.md`.

## 2026-12-29: PS5 controller

**Done**
- Chose the PS5 controller over the 8BitDo Ultimate 2, because Ubuntu has a driver made for it.
- Added `config/ps5_controller.yaml`. Robot code under `src/` is unchanged.

**Tested (laptop only, isolated from the robot)**
- Recorded the real button and stick numbers over USB cable.
- With simulated input, the robot commands are correct: nothing moves without L1, and letting go of L1 sends a stop.
- The start command loads the settings and opens the real controller.

**Not tested**
- Driving the robot, Bluetooth, and what happens if the controller disconnects while driving.

**Next**
1. Start only the laser scanners.

## 2026-12-29: Logins received

**Done**
- Got the logins for the router, the Jetson, the students' development PC and the battery monitor app from Heimir. They are kept outside the repo.
- Connected the laptop to the robot's Wi-Fi, and the robot's router to the home Wi-Fi.
- Updated `docs/ROBOT_SETUP.md`.

**Tested**
- The laptop has internet through the robot's router.
- The Jetson answers at `192.168.8.221`, and its SSH port is open.
- Logged in to the Jetson with the password. It runs Ubuntu 22.04.5.
- Added the laptop's SSH key to the Jetson. Login without a password works.
- No ROS 2 programs were running on the Jetson after start-up. Only `can0` is set up automatically.
- Backed up `rocket_ws`, `laser_merger_ws` and the maps to `~/robot_backup/2026-12-29` on the laptop. Checksums match.
- Installed CycloneDDS on the laptop. ROS 2 text messages went both ways between laptop and robot with `ROS_DOMAIN_ID=138`. No robot programs were started.
- Added both ROS 2 network settings to the laptop's `~/.bashrc`. A new terminal loads them.

**Found**
- The robot's code is commit `024823a` plus uncommitted changes. The differences from this repo are listed in step 7 of `docs/ROBOT_SETUP.md`.
- The Jetson uses CycloneDDS.
- The Jetson also has `~/gr4_ws` and `~/Nursing-Home-Robot`. They are not studied or backed up.

**Not tested**
- The battery monitor app.

**Next**
1. Decide what to do with `gr4_ws` and `Nursing-Home-Robot`.
2. Prepare the first motor test, step 8 in `docs/ROBOT_SETUP.md`.

## 2026-12-28: Connecting to the robot

**Done**
- Found the robot's Wi-Fi, `GL-AR300M-d28`. It comes from the robot's own GL.iNet router.
- Started `docs/ROBOT_SETUP.md`, the protocol for setting up, connecting to and using the robot.
- First files pushed to GitHub, so SSH to GitHub works.

**Tested**
- The robot's Wi-Fi is visible from the laptop with a strong signal.

**Not tested**
- Connecting to it. The password is not in the thesis or the repo.

**Decisions**
- Connect the robot's router to the home Wi-Fi, and the laptop to the robot's Wi-Fi.
- Do not factory-reset the router.

**Next**
1. Get the router passwords and the Jetson login. Asked Heimir, waiting for an answer.
2. Continue from step 3 in `docs/ROBOT_SETUP.md`.

## 2026-12-28: Laptop setup and first look at the code

**Done**
- Moved the repo from `~/ros2_ws/src/Rocket` to `~/Rocket`, because it is already a complete workspace.
- Built all 4 packages. `~/.bashrc` now loads the workspace in new terminals.
- Installed what SLAM, Nav2 and the Python nodes need: Nav2 (with `nav2_route`), `slam_toolbox`, `laser_filters`, `dual_laser_merger`, `joint_state_publisher_gui`, `xacro`, and Python serial, smbus and CAN.
- Added the thesis PDF to `.gitignore`.
- Made a visual guide to the robot and its ROS 2 network from the thesis and code: https://claude.ai/artifact/Ariy1DgfcSMJdkxVhJU3Zd (private link).
- Created `CLAUDE.md` and this log.

**Tested (laptop only)**
- The build finishes without errors. `rplidar_ros` gives compiler warnings.
- `rosdep check` passes.
- The robot description (URDF) loads.
- `rsp`, `slam` and `nav` launch files can be read by `ros2 launch`. No nodes were started.

**Not tested**
- Anything on the robot: motors, LiDARs, SLAM, navigation, docking.
- The SSH connection to GitHub.

**Found**
- The traps listed in `CLAUDE.md`.
- The motor driver limits forward and sideways speed to 0.20 m/s each, while Nav2 may ask for 0.40 m/s.
- The motor driver stops the wheels after 0.5 s without commands. The thesis says each ODrive also stops by itself after 1.0 s, but that setting is not in the repo.

**Decisions**
- No changes to the robot code until it has been tested on the robot.
- Use `CLAUDE.md` and this log instead of a memory plugin.
- Skip Graphify for now: our own code is small.
- Do not connect Claude directly to the running robot (ros-mcp-server) before it is tested and has a reliable emergency stop.

**Next**
1. Back up `~/laser_merger_ws` and `route_graph.geojson` from the Jetson.
2. Compare the code on the Jetson with this repo.
3. First test with the wheels off the ground: start `slam.launch.py`, check that the wheels stay still, then drive slowly and check each wheel's direction and that it stops.
4. Test the ODrives' own 1.0 s stop, also with the wheels off the ground.
5. After that, fix the hardcoded paths.
6. Decide whether to install the ros2-engineering-skills plugin, after reading its scripts.
