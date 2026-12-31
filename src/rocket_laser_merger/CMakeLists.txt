cmake_minimum_required(VERSION 3.5)
project(rocket_laser_merger)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake_auto REQUIRED)
ament_auto_find_build_dependencies()

ament_auto_add_library(rocket_laser_merger SHARED
  src/rocket_laser_merger.cpp)

rclcpp_components_register_node(rocket_laser_merger
  PLUGIN "rocket_merger_node::MergerNode"
  EXECUTABLE rocket_laser_merger_node)

ament_auto_package(INSTALL_TO_SHARE launch config)
