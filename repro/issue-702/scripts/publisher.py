import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


def main():
    rclpy.init()
    node = Node("zephyr")
    publisher = node.create_publisher(String, "/gripper/button/left", 10)

    count = 0
    try:
        while rclpy.ok():
            msg = String()
            msg.data = f"button {count}"
            publisher.publish(msg)
            count += 1
            rclpy.spin_once(node, timeout_sec=0.1)
            time.sleep(0.1)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
