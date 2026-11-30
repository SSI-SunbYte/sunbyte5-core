#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from sensor_msgs.msg import Image
from rclpy.qos import sensor_data
from cv_bridge import CvBridge
import cv2
import numpy as np


class VisionPipelineNode(Node):

    def __init__(self):
        super().__init__("vision_pipeline_node")
        self.subscription = self.create_subscription(
            Image,
            "/camera/image",
            self.image_callback,
            sensor_data)
        self.subscription

        self.publisher = self.create_publisher(Point, "/centre", 10)
        self.bridge = CvBridge()

        self.get_logger().info("")

    def image_callback(self, msg):
        cvImage = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

def main(args=None):
    rclpy.init(args=args)
    node = VisionPipelineNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
