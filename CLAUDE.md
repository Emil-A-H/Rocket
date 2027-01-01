# Rocket

ROS 2 Humble workspace for a mecanum robot that drives under a trolley, docks with two pins and moves it. The thesis calls it the SAKO Bot.

## Working rules

- Read the newest entries in `docs/LOG.md` before starting work.
- `docs/ROBOT_SETUP.md` is the protocol for setting up a computer, connecting to the robot and using it. When a step is tried or a fact is found, update its text and status there. Never write passwords in the repo.
- After each piece of work, add an entry to `docs/LOG.md`, newest first. Say what was tested and what was not.
- Do not change robot code (anything under `src/`) until the current version has been tested on the robot. `src/rocket_laser_merger` is an exception, because it is new. Remove this rule when that is done.
- Never publish to `/cmd_vel` or start a launch file that arms the motors unless the user has said the robot is ready.
- Do not commit the thesis PDF. It is over GitHub's 100 MiB limit and is in `.gitignore`.

## Two computers

| | Laptop | Robot (Jetson Orin NX) |
|---|---|---|
| Workspace | `~/Rocket` | `/home/rocket/rocket_ws` |
| Used for | Editing, RViz, game controller | Sensors, SLAM, Nav2, motors |

Both need `ROS_DOMAIN_ID=138` to see each other. The Jetson also uses CycloneDDS (`RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`), so the laptop should too.

## Build

Run from the workspace root, never from inside `src/`:

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

Compiler warnings from `rplidar_ros` are normal.

## Where things are

- `src/rocket`: our package. Its ROS name is `articubot_one`, not `rocket`.
- `src/rocket_laser_merger`: our merger with distance correction. Publishes `/merged_corrected`. The students' version stays unchanged on the robot.
- `src/rocket/launch/slam.launch.py`: make a map. Also starts Nav2.
- `src/rocket/launch/nav.launch.py`: navigate on a saved map (`map:=...yaml`).
- `src/rocket/nodes/odrive_can_test.py`: the real motor driver, despite its name. Arms all four motors at launch.
- `src/rocket/nodes/odom_publisher.py`: wheel odometry.
- `src/rocket/config/nav2_params.yaml`: Nav2 settings.
- `config/mapping.rviz`: RViz layout for making a map. Has no goal tool on purpose.
- `config/ps5_controller.yaml`: PS5 controller settings for driving from the laptop.
- `tools/wall_distance.py`: compares the laser scanners with a tape measure. Only listens.
- `tools/wheel_speeds.py`: shows the wheel speeds the motor program calculates from `/cmd_vel`. Runs on the laptop, not connected to the motors.
- `tools/motor_status.py`: shows if the motor controllers answer and are switched on. Only listens.
- `src/rplidar_ros`, `src/bno055`, `src/teleop_twist_keyboard`: third-party packages. Avoid editing them.
- `MAS500_Master_Thesis_WiktorHeimir_280526.pdf`: background, laptop only. Chapter 3 covers the software. Where it disagrees with the code, trust the code.

## Known traps

- The wheel covers are missing, so the robot must not drive until they are fitted (2026-12-30).
- The real speed is probably twice the `/cmd_vel` speed: `odom_publisher.py` doubles the motor speed, but `odrive_can_test.py` does not halve it. The odometry distance was measured and is right (2027-01-01), so the motor program is the one to fix. The speed itself is not measured yet.
- Launch files and `nav2_params.yaml` contain hardcoded `/home/rocket/...` paths, so SLAM and navigation do not run correctly on the laptop.
- The robot uses its own `dual_laser_merger` from `~/laser_merger_ws`, which is not in this repo. The apt version's launch file plays recorded demo scans instead of using the robot's LiDARs.
- `route_graph.geojson` is not in this repo, but `route_server` is set to load it. The file is on the robot, where `route_server` is not started.
- The robot's code has uncommitted changes that are not in this repo. See step 7 in `docs/ROBOT_SETUP.md`.
- RViz goals must go to `/goal_pose_raw`, not `/goal_pose`.
- `joystick.launch.py` publishes to `/cmd_vel_joy`, which the motor driver does not read.
- Nav2 and a game controller share `/cmd_vel` with nothing choosing between them. The controller is not an emergency stop.
- `articubot_one` does not declare its runtime dependencies, so `rosdep check` does not find everything that is missing.
