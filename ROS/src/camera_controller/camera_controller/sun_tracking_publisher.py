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

        self.videoFeed()

        self.get_logger().info("Sun tracking controller has started")

    
    def videoFeed(self):
        #defines the webcam to be used
        # cam = cv2.VideoCapture(0)
        # Temp code for testing with a video instead of a cam
        self.declare_parameter('source', '0')
        src = self.get_parameter('source').value # Gets value from command line
        src = int(src) if src.isdigit() else src
        cam = cv2.VideoCapture(src)


        #fail-safe for cam not opening
        if not cam.isOpened():
            print("Error - Camera couldn't be opened")  
            raise RuntimeError("CameraNotFound")
        while True:
            #pulls frame from cam feed
            ret, frame = cam.read()

            #checks frame was successfully retrieved
            if not ret:
                print("Error - Failed to capture frame")
                break

            #gets offset
            offset = self.sun_identification(frame)

            #calculates offset and prints 
            if offset is not None:
                print('X offset: ' + str(offset[0]))
                print('Y offset: ' + str(offset[1]))

            #releases resources and terminates program if 'q' pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
    def sun_identification(self, src):
        FILTER = 5
        #checks image was loaded correctly
        if src is None: 
            print("Error - File not found")
            raise FileNotFoundError

        #changes image to black and white
        image = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)

        #blur to reduce noise and to help prevent false circle detection
        image = cv2.medianBlur(image, FILTER)

        #gets image dimensions 
        h, w = image.shape

        #runs the hough circle algorithm and stores position of the sun
        sun = cv2.HoughCircles(image, cv2.HOUGH_GRADIENT, 1, h/16, param1=50, param2=10, minRadius=0, maxRadius=0)

        #calculates centre of the sun
        center = 0

        if sun is None:
            print("SunNotFound")

        if sun is not None:
            sun = np.uint16(np.around(sun))

            #gets center of the sun
            for i in sun[0, :]:
                center = (i[0], i[1])

            #calculates and returns the distance the sun is from the centre
            offsetY = abs(h/2 - center[1])
            offsetX = abs(w/2 - center[0])
            msg = Point()
            msg.x = offsetX
            msg.y = offsetY
            self.cmd_vel_publisher.publish(msg)
            print(f"Message published: [x offset: {msg.x}, y offset: {msg.y}]")

def main(args=None):
    rclpy.init(args=args)
    node = TrackSunNode()
    rclpy.spin(node)
    rclpy.shutdown()