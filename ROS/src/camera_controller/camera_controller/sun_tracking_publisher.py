#!usr/bin/env python3
import rclpy
from rclpy.node import Node
import cv2
import numpy as np
from geometry_msgs.msg import Point   # x, y, z as float64

class TrackSunNode(Node):
    def __init__(self):
        super().__init__("sun_tracker")

        self.cmd_vel_publisher = self.create_publisher(Point, "sun_position", 10)
        #defines the webcam to be used
        # cam = cv2.VideoCapture(0)

        # TEMP __________________________________________________________________________________________________
        # Temp code for testing with a video instead of a cam
        self.declare_parameter('source', '0')
        src = self.get_parameter('source').value # Gets value from command line
        src = int(src) if src.isdigit() else src
        self.cam = cv2.VideoCapture(src)

        #fail-safe for cam not opening
        if not self.cam.isOpened():
            self.get_logger().info("Error - Camera couldn't be opened")  
            raise RuntimeError("CameraNotFound")
        
        # Collects a frame every 30 seconds
        self.camera_fps = 30
        self.timer = self.create_timer(1 / self.camera_fps, self.timer_callback)
     
        self.get_logger().info("Sun tracking controller has started")


    def timer_callback(self):
        #pulls frame from cam feed
        ok, frame = self.cam.read()

        #checks frame was successfully retrieved
        if not ok:
            self.get_logger().info("Error - Failed to capture frame")
            self.timer.cancel()
            return
        self.sun_track(frame)


    def pre_processing(self, src):

        FILTER = 5
        THRESHOLD = 200

        #checks image was loaded correctly
        if src is None: 
            self.get_logger().info("Error - File not found")
            raise FileNotFoundError

        #changes image to black and white
        image = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)

        #sets any pixels below the threshold to 0 and anything above to 255
        #assumes sun is bright
        _, image = cv2.threshold(image, THRESHOLD, 255, cv2.THRESH_BINARY)

        #blur to reduce noise and to help prevent false circle detection
        image = cv2.medianBlur(image, FILTER)
        return image


    def hough(self, img):

        #gets image dimensions 
        h, w = img.shape

        #runs the hough circle algorithm and stores position of the sun
        sun = cv2.HoughCircles(img, cv2.HOUGH_GRADIENT, 1, h/16, param1=50, param2=10, minRadius=0, maxRadius=0)
        return sun


    def offset_calc(self, img, sun):

        #gets image dimensions 
        h, w = img.shape
        
        #calculates centre of the sun
        center = 0

        if sun is None:
            self.get_logger().info("SunNotFound")

        if sun is not None:
            img = np.uint16(np.around(sun))

            #gets center of the sun
            for i in img[0, :]:
                center = (i[0], i[1])

            #calculates and returns the distance the sun is from the centre
            offsetY = int((h/2 - center[1]))
            offsetX = int((w/2 - center[0]))
            return offsetX, offsetY


    def publish_offset(self, offset_x, offset_y):
        # Create a message of data type Point
        msg = Point()
        msg.x = float(offset_x)
        msg.y = float(offset_y)

        # Publish the message
        self.cmd_vel_publisher.publish(msg)
        self.get_logger().info(f"Message published: [x offset: {msg.x}, y offset: {msg.y}]")


    def sun_track(self, frame):
        # Calculate offset off a frame
        image = self.pre_processing(frame)
        sun = self.hough(image)
        result = self.offset_calc(image, sun)

        if result is None:
            self.get_logger().warning("Sun not found")
            return
        
        offset_x, offset_y = result
        self.publish_offset(offset_x, offset_y)


def main(args=None):
    rclpy.init(args=args)
    node = TrackSunNode()
    rclpy.spin(node)
    rclpy.shutdown()
    