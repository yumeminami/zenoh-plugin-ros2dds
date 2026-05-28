import argparse
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=2.0)
    args = parser.parse_args()

    rclpy.init()
    node = Node("zephyr")
    received = 0

    def on_message(msg: String):
        nonlocal received
        received += 1
        if received == 1:
            node.get_logger().info(f"first message: {msg.data}")

    node.create_subscription(String, "/gripper/button/left", on_message, 10)

    deadline = time.monotonic() + args.seconds
    try:
        while rclpy.ok() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
    finally:
        node.get_logger().info(f"received {received} messages")
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
