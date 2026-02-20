from collections.abc import Callable

import pyvirtualcam
import cv2

class VirtualCamera:

    def __init__(self):
        self.frame_width = None
        self.frame_height = None
        self.quit = False
        self.process_frame: Callable|None = None

    def set_processing(self, process: Callable|None):

        self.process_frame = process


    def run(self):

        cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # this is the magic!

        cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        self.frame_width = int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.frame_height = int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

        vcam = pyvirtualcam.Camera(width=self.frame_width, height=self.frame_height, fps=32)

        f_index = 0

        while not self.quit:

            ret, frame = cam.read()

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            if ret:

                if self.process_frame is not None:
                    frame = self.process_frame(frame, f_index)

                if frame.size > 0:

                    frame = cv2.resize(frame, (self.frame_width, self.frame_height))

                    vcam.send(frame)
                    vcam.sleep_until_next_frame()

                cv2.waitKey(1)
                f_index += 1