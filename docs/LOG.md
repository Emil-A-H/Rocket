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
