from pystray import Icon, Menu, MenuItem
from PIL import Image
import virtualCamera
import followingCamera
import tkinter as tk
from tkinter import messagebox
import threading

class VirtualCamTools:

    def __init__(self):

        self.virtualCamThread: threading.Thread|None = None
        self.settingsWindowThread: threading.Thread | None = None

        self.virtualCamObj = virtualCamera.VirtualCamera()
        self.followingCameraObj: followingCamera.FollowingCamera|None = None

        self.followingCameraState: bool = False
        self.virtualCamState: bool = True

        self.trayIcon = Icon(
            'VirtualCamTools',
            icon= Image.open('icon.png'),
            menu = Menu(
                MenuItem('VirtualCam', self.start_virtual_cam, checked=lambda item: self.virtualCamState),
                MenuItem('Following Camera', self.start_following_camera, checked=lambda item: self.followingCameraState),
                MenuItem('Settings', self.open_settings),
                MenuItem('Quit', action=self.quit)
            )
        )

        self.virtualCamThread = threading.Thread(target=self.virtualCamObj.run)
        self.virtualCamThread.start()

        self.trayIcon.run()

        return

    def start_virtual_cam(self, icon, item):
        self.virtualCamState = not item.checked

        if self.virtualCamState:
            self.virtualCamObj.quit = False
            self.virtualCamThread = threading.Thread(target=self.virtualCamObj.run)
            self.virtualCamThread.start()
        else:
            self.virtualCamObj.quit = True
            self.virtualCamThread.join()


    def start_following_camera(self, icon, item):
        self.followingCameraState = not item.checked

        if self.followingCameraState:
            self.followingCameraObj = followingCamera.FollowingCamera(self.virtualCamObj.frame_width,self.virtualCamObj.frame_height)
            self.virtualCamObj.set_processing(self.followingCameraObj.process_frame)
        else:
            self.virtualCamObj.set_processing(None)

    def open_settings(self):
        self.settingsWindowThread = threading.Thread(target=self.settings_window())
        self.settingsWindowThread.start()


    def settings_window(self):

        if self.followingCameraState is False or self.followingCameraState is None:
            messagebox.showerror("Error", "Start the following camera before accessing settings.", )
            return

        root = tk.Tk()
        root.geometry("300x200")
        root.title("Virtual Camera Settings")
        root.resizable(width=False, height=False)
        root.iconphoto(True, tk.PhotoImage(file='icon.png'))
        root.attributes("-topmost", True)
        root.attributes("-toolwindow", True)
        root.protocol("WM_DELETE_WINDOW", root.destroy)


        follow_cam_settings_frame = tk.LabelFrame(root, text="Following Camera Settings")

        x_offset_label_frame = tk.Frame(follow_cam_settings_frame)

        tk.Label(x_offset_label_frame, text="X Offset").pack(side="left")
        x_offset_label_frame.pack(fill="x")

        self.x_offset_var = tk.IntVar(value=self.followingCameraObj.x_offset)
        self.x_offset_var.trace_add("write", self.update_x_offset)

        tk.Scale(follow_cam_settings_frame, from_=-100, to=100, orient="horizontal", length=290, variable=self.x_offset_var).pack()


        y_offset_label_frame = tk.Frame(follow_cam_settings_frame)

        tk.Label(y_offset_label_frame, text="Y Offset").pack(side="left")
        y_offset_label_frame.pack(fill="x")

        self.y_offset_var = tk.IntVar(value=self.followingCameraObj.y_offset)
        self.y_offset_var.trace_add("write", self.update_y_offset)

        tk.Scale(follow_cam_settings_frame, from_=-100, to=100, orient="horizontal", length=290, variable=self.y_offset_var).pack()


        zoom_label_frame = tk.Frame(follow_cam_settings_frame)

        tk.Label(zoom_label_frame, text="Zoom").pack(side="left")
        zoom_label_frame.pack(fill="x")

        self.zoom_var = tk.DoubleVar(value=self.followingCameraObj.scale_multiplier)
        self.zoom_var.trace_add("write", self.update_zoom)

        tk.Scale(follow_cam_settings_frame, from_=0.0, to=5.0, orient="horizontal", length=290, digits=3, resolution=0.01, variable=self.zoom_var).pack()


        smoothing_label_frame = tk.Frame(follow_cam_settings_frame)

        tk.Label(smoothing_label_frame, text="Smoothing").pack(side="left")
        smoothing_label_frame.pack(fill="x")

        self.smoothing_var = tk.IntVar(value=self.followingCameraObj.buff_len)
        self.smoothing_var.trace_add("write", self.update_smoothing)

        tk.Scale(follow_cam_settings_frame, from_=0, to=50, orient="horizontal", length=290, variable=self.smoothing_var).pack()

        tk.Button(text="Close", command=root.destroy).pack(side="bottom", padx=10, pady=10)

        follow_cam_settings_frame.pack(fill="x", pady=10, padx=10)

        root.mainloop()

    def update_y_offset(self, var, index, mode):
        self.followingCameraObj.y_offset = self.y_offset_var.get()

    def update_x_offset(self, var, index, mode):
        self.followingCameraObj.x_offset = self.x_offset_var.get()

    def update_zoom(self, var, index, mode):
        self.followingCameraObj.scale_multiplier = self.zoom_var.get()

    def update_smoothing(self, var, index, mode):
        self.followingCameraObj.buff_len = self.smoothing_var.get()

    def quit(self):
        self.trayIcon.stop()
        self.virtualCamObj.quit = True
        if self.virtualCamThread is not None:
            self.virtualCamThread.join()



if __name__ == '__main__':
    tools = VirtualCamTools()