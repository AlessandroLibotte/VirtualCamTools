import cv2
import numpy as np
import mediapipe as mp


class FollowingCamera:

    def __init__(self, f_width:int, f_height:int):

        self.frame_width = f_width
        self.frame_height = f_height

        self.scale_multiplier = 3
        self.x_offset = 0
        self.y_offset = -30


        self.options = mp.tasks.vision.FaceDetectorOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path='blaze_face_short_range.tflite'),
            running_mode=mp.tasks.vision.RunningMode.LIVE_STREAM,
            result_callback=self.get_result)

        self.detector = mp.tasks.vision.FaceDetector.create_from_options(self.options)

        self.buff_len = 20
        self.center_buff = []
        self.scale_buff = []

    def get_result(self, result: mp.tasks.vision.FaceDetectorResult, output_image: mp.Image, timestamp_ms: int):

        for detection in result.detections:

            bbox = detection.bounding_box

            center_point = bbox.origin_x + (bbox.width//2) + self.x_offset, bbox.origin_y + (bbox.height//2) + self.y_offset

            scale = (bbox.width/self.frame_width) * self.scale_multiplier

            self.center_buff.append(center_point)
            if len(self.center_buff) > self.buff_len:
                self.center_buff.pop(0)

            self.scale_buff.append(scale)
            if len(self.scale_buff) > self.buff_len:
                self.scale_buff.pop(0)


    def process_frame(self, frame: np.ndarray, f_index: int):

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)

            self.detector.detect_async(mp_image, f_index)

            if len(self.scale_buff) > 0 and len(self.center_buff) > 0:

                scale = 0
                for s in self.scale_buff:
                    scale += s
                scale /= len(self.scale_buff)

                new_frame_width = int(self.frame_width * scale)
                new_frame_height = int(self.frame_height * scale)

                center_point_x = 0
                center_point_y = 0
                for c in self.center_buff:
                    center_point_x += c[0]
                    center_point_y += c[1]
                center_point_x = center_point_x//len(self.center_buff)
                center_point_y = center_point_y//len(self.center_buff)

                new_frame_start = [center_point_x - new_frame_width // 2, center_point_y - new_frame_height // 2]
                new_frame_end = [center_point_x + new_frame_width // 2, center_point_y + new_frame_height // 2]

                if new_frame_end[0] > self.frame_width:
                    new_frame_end[0] = self.frame_width
                    new_frame_start[0] = self.frame_width - new_frame_width

                if new_frame_end[1] > self.frame_height:
                    new_frame_start[1] = self.frame_height - new_frame_height
                    new_frame_end[1] = self.frame_height

                if new_frame_start[0] < 0:
                    new_frame_start[0] = 0
                    new_frame_end[0] = new_frame_width

                if new_frame_start[1] < 0:
                    new_frame_start[1] = 0
                    new_frame_end[1] = new_frame_height

                # cv2.rectangle(frame, new_frame_start, new_frame_end, (255, 0, 0), 3)

                frame = frame[new_frame_start[1]:new_frame_end[1], new_frame_start[0]:new_frame_end[0], :]

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            return frame


