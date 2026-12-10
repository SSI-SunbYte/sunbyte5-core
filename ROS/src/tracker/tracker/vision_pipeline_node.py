#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from sensor_msgs.msg import Image
from rclpy.qos import qos_profile_sensor_data
from cv_bridge import CvBridge
import cv2
import numpy as np

class VisionPipelineNode(Node):

    def __init__(self):
        super().__init__("vision_pipeline_node")
        self.get_logger().info("VisionPipelineNode started, waiting for /camera/image...")

        self.subscription = self.create_subscription(
            Image,
            "/camera/image",
            self.imageCallback,
            qos_profile_sensor_data)
        self.subscription

        self.publisher = self.create_publisher(Point, "/centre", 10)
        self.bridge = CvBridge()

    def imageCallback(self, msg):
        cvImage = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

        hsv = cv2.cvtColor(cvImage, cv2.COLOR_BGR2HSV)

        lowerBound = np.array([40, 70, 70])
        upperBound = np.array([80, 255, 255])
        mask = cv2.inRange(hsv, lowerBound, upperBound)

        M = cv2.moments(mask)
        if M["m00"] > 0:
            c = Point()
            c.x = float(M["m10"]/M["m00"])
            c.y = float(M["m01"]/M["m00"])
            self.publisher.publish(c)

def main(args=None):
    rclpy.init(args=args)
    node = VisionPipelineNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
