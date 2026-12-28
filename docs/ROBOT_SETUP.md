# Robot setup protocol

How to set up a computer, connect it to the Rocket robot and use it. Written for both people and AI assistants. Update it whenever something new is confirmed.

**Last updated:** 2026-12-28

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
| 3. Laptop connected to the robot's Wi-Fi | Waiting for the password |
| 4. Robot's router on the home Wi-Fi | Not tried |
| 5. SSH to the Jetson | Not tried, login unknown |
| 6. ROS 2 between laptop and robot | Not tried |
| 7. Backup of the robot | Not tried |
| 8. First motor test | Not tried |

## Safety first

- Lift the wheels off the ground before switching the robot on. We do not know if anything starts automatically.
- The robot has two emergency stops, one on each side (from thesis). Find both, and check that they really cut power to the motors, before the first motor test.
- `slam.launch.py` and `nav.launch.py` switch on all four motors. The robot moves as soon as something publishes to `/cmd_vel`.
- The game controller is not an emergency stop.
- AI assistants: do not start launch files that arm the motors or publish to `/cmd_vel` unless the user has said the robot is ready.

## Facts

| What | Value | Status |
|---|---|---|
| Laptop | ASUS ZenBook, Ubuntu 22.04.5 LTS, Python 3.10.12 | Confirmed |
| ROS 2 version | Humble, on both laptop and robot | Laptop confirmed, robot from thesis |
| Robot computer | NVIDIA Jetson Orin NX | From thesis |
| Robot username | Probably `rocket` (from the folder `/home/rocket`) | Unknown |
| Robot workspace | `/home/rocket/rocket_ws` | From thesis and code |
| Robot LiDAR merger | `~/laser_merger_ws` on the robot, not in this repo | From thesis |
| Router | GL.iNet GL-AR300M16-EXT, 2.4 GHz only | Model from thesis |
| Robot's Wi-Fi name | `GL-AR300M-d28` | Confirmed |
| Router page | `http://192.168.8.1` (factory default) | Not tried |
| Jetson IP address | | Unknown |
| ROS domain | `ROS_DOMAIN_ID=138` | From thesis |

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

**Status: Waiting for the password**

The password is not in the thesis or in this repo. It may be on the label under the router.

```bash
nmcli --ask device wifi connect GL-AR300M-d28
```

The laptop has no internet on this network until step 4 is done. To go back, choose your home Wi-Fi in the Wi-Fi menu.

If the Wi-Fi password cannot be found, connect a network cable from the laptop to the router's LAN port. Do not factory-reset the router. That could erase settings the robot depends on.

## 4. Connect the robot's router to the home Wi-Fi

**Status: Not tried**

Goal: laptop → robot's router → home Wi-Fi → internet. The laptop stays on the robot's Wi-Fi. If it stays on the home Wi-Fi instead, the router will normally block SSH and ROS 2 traffic to the Jetson.

1. Open `http://192.168.8.1` and log in with the router's admin password.
2. Go to Internet → Repeater and scan.
3. Choose your home Wi-Fi (2.4 GHz) and enter its password. Do not choose Extender or WDS.
4. Wait a minute and reconnect to `GL-AR300M-d28` if needed.
5. Check that a website opens.
6. Find the Jetson's IP address under Clients, and add it to Facts above.

If the Jetson is not listed, connect a screen and keyboard to it and run `ip -br addr`.

## 5. Log in to the Jetson

**Status: Not tried**

Replace `JETSON_IP`. The username is a guess.

```bash
ssh rocket@JETSON_IP
```

Then write down what is on the robot, and update Facts:

```bash
lsb_release -ds; ls /opt/ros ~ ~/rocket_ws/src ~/maps
```

## 6. Check ROS 2 between laptop and robot

**Status: Not tried**

Both computers must use the same domain number. Set it in every terminal, on both:

```bash
export ROS_DOMAIN_ID=138
```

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

**Status: Not tried**

Run on the laptop. These parts of the robot are not in this repo:

```bash
mkdir -p ~/robot_backup
scp -r rocket@JETSON_IP:laser_merger_ws/src ~/robot_backup/laser_merger_src
scp -r rocket@JETSON_IP:rocket_ws/src ~/robot_backup/rocket_ws_src
scp -r rocket@JETSON_IP:maps ~/robot_backup/maps
```

Check that `route_graph.geojson` is in the `rocket` config folder. Then compare the robot's code with this repo.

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
| Drive with a game controller | Laptop | `ros2 launch teleop_twist_joy teleop-launch.py joy_config:=xbox` |
| See the map and set goals | Laptop | `rviz2` |

Save the map while `slam.launch.py` is still running, on the Jetson:

```bash
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap "{name: {data: '/home/rocket/maps/MAP_NAME'}}"
```

In RViz, set the 2D Goal Pose tool's topic to `/goal_pose_raw`.

First test, with the wheels off the ground:

1. Start `slam.launch.py`. The wheels must stay still.
2. Drive slowly with the game controller. Check each wheel's direction.
3. Let go. The wheels must stop.
4. Press each emergency stop. The motors must lose power.

## Problems we have met

| Problem | Solution |
|---|---|
| Launch files fail with `xacro` not found | Install `ros-humble-xacro` |
| `nmcli` opens a scrolling list | Press `q`, or add `\| cat` to the command |
| `Secrets were required, but not provided` | The Wi-Fi password was missing or wrong. Try again. If it does not ask for a password, run `nmcli connection delete GL-AR300M-d28` first |
| SLAM and navigation do not run correctly on the laptop | Expected. The code has fixed `/home/rocket/...` paths. Run them on the Jetson |

## Still to find out

- [ ] Router Wi-Fi password and admin password
- [ ] Jetson username and password
- [ ] Jetson IP address, and whether it is connected to the router by cable
- [ ] Whether anything starts automatically when the robot is switched on
- [ ] What the emergency stops cut power to
- [ ] Ubuntu and ROS 2 version on the Jetson
- [ ] Which game controller is used, and its enable button

More background: [CLAUDE.md](../CLAUDE.md) for code layout and known traps, [LOG.md](LOG.md) for the history.
