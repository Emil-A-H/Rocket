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
