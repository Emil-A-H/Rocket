# Robot setup protocol

How to set up a computer, connect it to the Rocket robot and use it. Written for both people and AI assistants. Update it whenever something new is confirmed.

**Last updated:** 2026-12-30

Each step has a status:

- **Confirmed**: we did it and it worked.
- **From thesis** or **From code**: written there, but we have not tried it.
- **Not tried**: our best plan so far.
- **Unknown**: we still need to find out.

**Never write passwords in this file.** It is stored on GitHub. Keep them in a password manager.

## Where we are now

| Step | Status |
|---|---|
| 1. Laptop ready | Confirmed |
| 2. Robot's Wi-Fi visible | Confirmed |
| 3. Laptop connected to the robot's Wi-Fi | Confirmed |
| 4. Robot's router on the home Wi-Fi | Confirmed |
| 5. SSH to the Jetson | Confirmed, with password and with SSH key |
| 6. ROS 2 between laptop and robot | Confirmed with text messages, both ways |
| 7. Backup of the robot | Confirmed, except `gr4_ws` and `Nursing-Home-Robot` |
| 8a. Laser scanners and merging | Confirmed. The scanners disagree on far distances |
| 8b. First motor test | Drives on the floor with the PS5 controller (Emil, 2027-01-01). Real speed and unplugging the controller not reported |
| 8c. Make a map | Done by hand-driving (Emil, 2027-01-01). Map quality not checked yet |

## Safety first

- Lift the wheels off the ground before switching the robot on. On 2026-12-29 no ROS 2 programs were running after start-up. Only the CAN connection to the motor controllers (`can0`) comes up by itself.
- **Do not drive the robot until the wheel covers are fitted.** Without them the wheels can catch the cables inside the robot (2026-12-30).
- The robot has two emergency stops, one on each side. They cut the power to the whole robot, including the Jetson (from Emil). Use `sudo shutdown now` for a normal shutdown, because a sudden power cut can damage files.
- `slam.launch.py` and `nav.launch.py` switch on all four motors. The robot moves as soon as something publishes to `/cmd_vel`.
- The game controller is not an emergency stop.
- The motor program switches a motor back on by itself about 2 seconds after it was switched off, if the motor controller reports no error (from code).
- Stopping the motor program sets the speed to 0 but does not switch the motors off (from code).
- AI assistants: do not start launch files that arm the motors or publish to `/cmd_vel` unless the user has said the robot is ready.

## Facts

| What | Value | Status |
|---|---|---|
| Laptop | ASUS ZenBook, Ubuntu 22.04.5 LTS, Python 3.10.12 | Confirmed |
| ROS 2 version | Humble, on both laptop and robot | Confirmed |
| Robot computer | NVIDIA Jetson Orin NX, Ubuntu 22.04.5 LTS, kernel 5.15.185-tegra | Model from thesis, versions confirmed |
| Jetson username | `rocket` | Confirmed |
| Students' development PC username | `rocket` | From Heimir, not tried |
| Battery monitor (Daly BMS) | Has a phone app with its own password | From Heimir, not tried |
| Passwords | Kept outside this repo. Ask Emil or Heimir | |
| Robot workspace | `/home/rocket/rocket_ws` | Confirmed |
| Robot LiDAR merger | `~/laser_merger_ws` on the robot, not in this repo | Confirmed |
| Other workspaces on the robot | `~/gr4_ws` (cameras, ArUco, elevator, missions) and `~/Nursing-Home-Robot`. Not studied yet | Confirmed |
| Maps on the robot | `mekagangen`, `test` and `viggo` in `/home/rocket/maps` | Confirmed |
| Router | GL.iNet GL-AR300M16-EXT, 2.4 GHz only | Model from thesis |
| Robot's Wi-Fi name | `GL-AR300M-d28` | Confirmed |
| Router page | `http://192.168.8.1` | Confirmed |
| Jetson IP address | `192.168.8.221`, connected to the router by cable. Shown as `rocket` under Clients | Confirmed 2026-12-29. May change |
| ROS domain | `ROS_DOMAIN_ID=138`, set in the Jetson's `~/.bashrc` | Confirmed |
| ROS 2 network software | The Jetson uses CycloneDDS (`rmw_cyclonedds_cpp`) with `~/cyclone_config.xml`. That file lists an old computer address, `10.245.30.48` | Confirmed |

## 1. Prepare the laptop

**Status: Confirmed**

Use Ubuntu 22.04. ROS 2 Humble is made for it. Do not upgrade the system Python, because Humble depends on version 3.10.

Install ROS 2 Humble by following the [official guide](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html), with these packages:

```bash
sudo apt install ros-humble-desktop ros-dev-tools
```

Then install what this robot needs:

```bash
sudo apt install ros-humble-navigation2 ros-humble-nav2-common ros-humble-nav2-route ros-humble-slam-toolbox ros-humble-laser-filters ros-humble-dual-laser-merger ros-humble-joint-state-publisher-gui ros-humble-xacro ros-humble-joy ros-humble-teleop-twist-joy python3-serial python3-smbus python3-can
```

`rosdep check` does not find all of these, because `articubot_one` does not declare them.

Get the code and build it. This needs an SSH key that is added to GitHub:

```bash
git clone git@github.com:Emil-A-H/Rocket.git ~/Rocket
cd ~/Rocket
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

Compiler warnings from `rplidar_ros` are normal. The last lines should say `4 packages finished`.

Load ROS 2 and the workspace in every new terminal. Run each line only once:

```bash
echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
echo 'source ~/Rocket/install/setup.bash' >> ~/.bashrc
```

Check it in a new terminal:

```bash
ros2 pkg prefix articubot_one
```

It should print a path ending in `Rocket/install/articubot_one`.

<details>
<summary>Exact versions on the laptop, 2026-12-28</summary>

| Package | Version |
|---|---|
| ros-humble-desktop | 0.10.0 |
| ros-humble-navigation2, nav2-common, nav2-route | 1.1.20 |
| ros-humble-slam-toolbox | 2.6.10 |
| ros-humble-laser-filters | 2.0.9 |
| ros-humble-dual-laser-merger | 0.1.1 |
| ros-humble-joint-state-publisher-gui | 2.4.0 |
| ros-humble-xacro | 2.1.1 |
| ros-humble-teleop-twist-joy | 2.4.8 |
| ros-humble-joy | 3.3.0 |
| ros-humble-rviz2 | 11.2.30 |
| python3-serial | 3.5 |
| python3-smbus | 4.3 |
| python3-can | 3.3.2 |

</details>

## 2. Find the robot's Wi-Fi

**Status: Confirmed**

The robot has its own router and makes its own Wi-Fi. It does not need to know your home Wi-Fi first.

1. Lift the wheels and switch the robot on.
2. Wait about two minutes.
3. List the networks:

```bash
nmcli device wifi list --rescan yes | cat
```

`GL-AR300M-d28` should be in the list. If it is missing, check that the router has power. The thesis says it can restart when the USB power dips.

## 3. Connect the laptop to the robot

**Status: Confirmed**

The password is not in this repo. Ask Emil or Heimir.

```bash
nmcli --ask device wifi connect GL-AR300M-d28
```

The laptop has no internet on this network until step 4 is done. To go back, choose your home Wi-Fi in the Wi-Fi menu.

If the Wi-Fi password cannot be found, connect a network cable from the laptop to the router's LAN port. Do not factory-reset the router. That could erase settings the robot depends on.

## 4. Connect the robot's router to the home Wi-Fi

**Status: Confirmed.** The laptop has internet and reaches the Jetson through the robot's Wi-Fi.

Goal: laptop → robot's router → home Wi-Fi → internet. The laptop stays on the robot's Wi-Fi. If it stays on the home Wi-Fi instead, the router will normally block SSH and ROS 2 traffic to the Jetson.

1. Open `http://192.168.8.1` and log in with the router's admin password.
2. Go to Internet → Repeater and scan.
3. Choose your home Wi-Fi (2.4 GHz) and enter its password. Do not choose Extender or WDS.
4. Wait a minute and reconnect to `GL-AR300M-d28` if needed.
5. Check that a website opens.
6. Find the Jetson's IP address under Clients, and add it to Facts above.

If the Jetson is not listed, connect a screen and keyboard to it and run `ip -br addr`.

## 5. Log in to the Jetson

**Status: Confirmed, with password and with SSH key**

Do not run `apt upgrade` on the Jetson before the backup is done and the robot has been tested. About 1000 updates are waiting, and they could change ROS 2 or the drivers.

If the address has changed, look it up under Clients in the router page.

```bash
ssh rocket@192.168.8.221
```

Optional, on the laptop: add your SSH key, so you do not need the password each time.

```bash
ssh-copy-id rocket@192.168.8.221
```

Then log in, write down what is on the robot, and update Facts:

```bash
lsb_release -ds; ls /opt/ros ~ ~/rocket_ws/src ~/maps
```

## 6. Check ROS 2 between laptop and robot

**Status: Confirmed 2026-12-29.** Text messages went both ways, and the laptop receives data from both laser scanners.

The Jetson uses CycloneDDS. Install it on the laptop, so both use the same:

```bash
sudo apt install ros-humble-rmw-cyclonedds-cpp
```

Then add both network settings to the laptop's `~/.bashrc`. Run each line only once, then open a new terminal:

```bash
echo 'export ROS_DOMAIN_ID=138' >> ~/.bashrc
echo 'export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp' >> ~/.bashrc
```

From then on, ROS 2 commands on the laptop can reach the robot whenever it is on the robot's Wi-Fi.

The Jetson's `cyclone_config.xml` works as it is, even though it lists an old computer address.

Both computers must use the same domain number, 138. The Jetson already sets it in its `~/.bashrc`.

Test the connection without starting any part of the robot. On the Jetson:

```bash
source /opt/ros/humble/setup.bash
ros2 run demo_nodes_cpp talker
```

On the laptop:

```bash
ros2 run demo_nodes_cpp listener
```

The laptop should print `I heard: [Hello World: ...]`. If the Jetson does not have `demo_nodes_cpp`, run this there instead:

```bash
ros2 topic pub /connection_test std_msgs/msg/String "{data: hello}"
```

and `ros2 topic echo /connection_test` on the laptop. Stop with Ctrl+C.

## 7. Back up the robot before changing anything

**Status: Confirmed 2026-12-29**

The backup is on Emil's laptop in `~/robot_backup/2026-12-29`. Checksums matched the robot. It contains `rocket_ws` and `laser_merger_ws` (without build output), the maps, the route scripts, `cyclone_config.xml` and `can0-up.service`.

Not backed up: `~/gr4_ws` and `~/Nursing-Home-Robot`.

To make a new one, run this on the laptop with a new date:

```bash
B=~/robot_backup/YYYY-MM-DD; mkdir -p $B
rsync -a --exclude=/build --exclude=/install --exclude=/log --exclude='browse.vc.db*' rocket@192.168.8.221:rocket_ws/ $B/rocket_ws/
rsync -a --exclude=/build --exclude=/install --exclude=/log rocket@192.168.8.221:laser_merger_ws/ $B/laser_merger_ws/
rsync -a rocket@192.168.8.221:maps/ $B/maps/
```

### Robot code compared with this repo

The robot is on commit `024823a` with changes that were never committed. Everything under `src/` is the same except:

| File in `src/rocket` | On the robot |
|---|---|
| `config/nav2_params.yaml` | `inflation_radius` is 0.2 in both costmaps. This repo has 0.1 |
| `launch/navigation_launch.py` | Does not start `route_server`. This repo does |
| `config/route_graph.geojson` | Only on the robot |
| `config/route_graph.qgis_original.geojson` | Only on the robot |
| `config/nav2_params.yaml.bak` | Only on the robot (old copy) |
| `nodes/velocity_limiter.py` | Only on the robot. No launch file uses it |

## 8. Use the robot

**Status: From thesis, not tried**

In every terminal on the Jetson:

```bash
source /opt/ros/humble/setup.bash
source ~/laser_merger_ws/install/setup.bash
source ~/rocket_ws/install/setup.bash
export ROS_DOMAIN_ID=138
```

| Task | Where | Command |
|---|---|---|
| Make a map | Jetson | `ros2 launch articubot_one slam.launch.py` |
| Navigate on a saved map | Jetson | `ros2 launch articubot_one nav.launch.py map:=/home/rocket/maps/MAP_NAME.yaml` |
| Drive with the PS5 controller | Laptop | `ros2 launch teleop_twist_joy teleop-launch.py config_filepath:=$HOME/Rocket/config/ps5_controller.yaml` |
| See the map and set goals | Laptop | `rviz2` |

### PS5 controller

**Status: Confirmed on the laptop 2027-01-01, by USB cable.** To test without the robot, run `export ROS_DOMAIN_ID=77` in each terminal first, then look at `/joy` and `/cmd_vel`. Bluetooth and driving the robot have not been tried. The students used an Xbox controller with `joy_config:=xbox` (from thesis).

- Hold **L1** to drive. Let go to stop.
- **Left stick**: forward, back and sideways, up to 0.1 m/s on each axis.
- **Right stick**: turn, up to 0.3 rad/s.
- **Cross (✕) undocks and square (□) docks, even when L1 is not held** (from code). Keep fingers away from the docking pins.

Speeds and buttons are set in `config/ps5_controller.yaml`. The motor driver never allows a command over 0.2 m/s on each axis. **The real speeds may be twice as high.** See "First motor test".

Save the map while `slam.launch.py` is still running, on the Jetson:

```bash
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap "{name: {data: '/home/rocket/maps/MAP_NAME'}}"
```

In RViz, set the 2D Goal Pose tool's topic to `/goal_pose_raw`.

### Make a map by driving

**Status: Done by Emil 2027-01-01.** `slam.launch.py` starts its own motor program, so stop `odrive_can_test.py` first. Two at once would both control the motors. It also starts Nav2, which only drives if it gets a goal.

1. Jetson: `ros2 launch articubot_one slam.launch.py`. A normal new terminal finds all packages.
2. Laptop: run `ros2 topic hz /merged`. Do not drive if no data comes. Then start the PS5 controller program.
3. Laptop: `rviz2 -d ~/Rocket/config/mapping.rviz`. This layout has no goal tool, so a click cannot make the robot drive.
4. Check the odometry before mapping. Run `ros2 topic echo --once /odom --field pose.pose.position`, drive exactly 1 m straight forward by tape measure at full stick, time it, and run it again. `x` must grow by about 1.0. If it grows by about 2.0, the odometry shows double: do not map. The drive should take about 10 seconds. About 5 means the robot drives at twice the command.
5. Drive slowly along the walls and finish where you started. The scans only reach 5 m.
6. Save with the command above before stopping the launch file. Use a new name, because an old map with the same name may be overwritten.

### Laser scanners only

**Status: Confirmed 2026-12-29.** Does not start the wheel motors. On the Jetson, in one terminal each:

```bash
ros2 launch rplidar_ros rplidar_a2m12_launch_front.py
```

```bash
ros2 launch rplidar_ros rplidar_a2m12_launch_rear.py
```

Expect about 12 messages per second on `/scan_front_raw` and `/scan_rear_raw`, with 1800 points each. Stop with Ctrl+C. The rear one took about 10 seconds to close.

### Merge the two scanners

**Status: Confirmed 2026-12-29.** Does not start the wheel motors. Start both scanners first. Then on the Jetson, in one terminal each:

```bash
ros2 run laser_filters scan_to_scan_filter_chain --ros-args --params-file ~/rocket_ws/src/rocket/config/laser_filter_front.yaml -r scan:=/scan_front_raw -r scan_filtered:=/scan_front
```

```bash
ros2 run laser_filters scan_to_scan_filter_chain --ros-args --params-file ~/rocket_ws/src/rocket/config/laser_filter_rear.yaml -r scan:=/scan_rear_raw -r scan_filtered:=/scan_rear
```

```bash
source ~/laser_merger_ws/install/setup.bash
ros2 launch dual_laser_merger demo_laser_merger.launch.py
```

The red `rviz2` error about the display is expected over SSH. In RViz on the laptop, set Fixed Frame to `base_link` and add `/merged`. Both filters get the same node name, so rqt shows only one of them.

### Merger with distance correction

**Status: Tested on the laptop with recorded scans. Not tried on the robot.** Our own version is `src/rocket_laser_merger`. It publishes `/merged_corrected` and can run next to the original. See its README. To put it on the robot, run this on the laptop:

```bash
ssh rocket@192.168.8.221 mkdir -p rocket_merger_ws/src
scp -r ~/Rocket/src/rocket_laser_merger rocket@192.168.8.221:rocket_merger_ws/src/
```

Then on the Jetson:

```bash
cd ~/rocket_merger_ws && colcon build --symlink-install
source ~/rocket_merger_ws/install/setup.bash
ros2 launch rocket_laser_merger merger.launch.py
```

### First motor test

On 2026-12-29 all four motor controllers answered on `can0`, switched off and with no errors.

With the wheels off the ground, check that all four motor controllers answer and are off. This only listens:

```bash
ssh rocket@192.168.8.221 python3 -u - < ~/Rocket/tools/motor_status.py
```

Test the controller connection before switching on the motors. Start the controller program on the laptop, run `ros2 topic echo /cmd_vel` on the Jetson, and hold L1 while moving a stick.

To see the wheel speeds the motor program calculates from the controller, run this on the laptop while the controller program runs. It uses the real calculation but is not connected to the motors:

```bash
python3 ~/Rocket/tools/wheel_speeds.py
```

Then, with the wheel covers fitted and the wheels off the ground:

1. On the Jetson, start only the motor program: `python3 ~/rocket_ws/src/rocket/nodes/odrive_can_test.py`. This switches on all four motors, but starts no navigation that could also drive. The wheels must stay still.
2. Drive slowly with the game controller. Check each wheel's direction.
3. Check the speed. Put tape on one wheel, hold the left stick fully forward (0.1 m/s) and count the turns for 20 seconds. About 5 turns: the command is correct and the odometry shows double. About 10 turns: the robot drives at twice the commanded speed. Do not drive on the floor until this is known.
4. Let go. The wheels must stop.
5. Hold L1 and drive slowly, then unplug the controller. The wheels must stop. Repeat with Bluetooth before driving wirelessly.

## Problems we have met

| Problem | Solution |
|---|---|
| Launch files fail with `xacro` not found | Install `ros-humble-xacro` |
| `nmcli` opens a scrolling list | Press `q`, or add `\| cat` to the command |
| `Secrets were required, but not provided` | The Wi-Fi password was missing or wrong. Try again. If it does not ask for a password, run `nmcli connection delete GL-AR300M-d28` first |
| `Connection closed` at the SSH password prompt | Probably waited too long. Run `ssh` again and type the password right away |
| Laser scanners fail with `code: 80008004`, and `journalctl -k` on the Jetson shows `cp210x ... failed set request ... status: -110` | The scanners' USB connections have stopped answering. Shut down the Jetson with `sudo shutdown now`, switch the robot off for 10 seconds and on again. Worked on 2026-12-29 |
| RViz says `Frame [map] does not exist` while mapping | No laser data reaches `slam_toolbox`. Run `ros2 topic hz /merged`. If nothing comes, look for `rplidar_node` errors (`SL_RESULT_OPERATION_TIMEOUT`, `process has died`) where `slam.launch.py` runs. On 2027-01-01 the front scanner did not start. See the next row |
| A scanner fails with `SL_RESULT_OPERATION_TIMEOUT` and does not spin | Switch the power off. Check the scanner's adapter board: the cable to the USB hub, the cable directly to the Jetson (probably power) and the cable to the scanner. Swapping the two Jetson cables fixed it on 2027-01-01. The adapters are found by ID, so their USB ports do not matter |
| Front and rear scans line up near the robot but not far away | The two scanners measure distance differently, 5 cm at 2.4 m and 12 cm at 4.1 m. The front one measures about 2% short. `src/rocket_laser_merger` corrects it. Check with `tools/wall_distance.py`. The filters remove everything beyond 5 m, which limits the effect. See `docs/LOG.md`, 2026-12-29 |
| SLAM and navigation do not run correctly on the laptop | Expected. The code has fixed `/home/rocket/...` paths. Run them on the Jetson |

## Still to find out

- [x] Router Wi-Fi password and admin password (received)
- [x] Jetson username and password (received)
- [x] Jetson IP address, and whether it is connected to the router by cable
- [x] Whether anything starts automatically when the robot is switched on (only `can0`)
- [x] What the emergency stops cut power to (the whole robot)
- [x] Ubuntu version on the Jetson
- [x] ROS 2 version on the Jetson (Humble)
- [ ] Whether the robot drives at twice the commanded speed. Likely, because the odometry distance is right (0.8604 m shown, 0.865 m measured). Confirm with `ros2 topic echo /odom --field twist.twist.linear.x` at full stick: about 0.2 means double
- [ ] What `gr4_ws` and `Nursing-Home-Robot` are, who owns them, and whether they need a backup
- [x] Which game controller is used, and its enable button (PS5, L1)

More background: [CLAUDE.md](../CLAUDE.md) for code layout and known traps, [LOG.md](LOG.md) for the history.
