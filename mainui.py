import os

import predict
import cv2
from tkinter import *
import tkinter as tkinter
from tkinter import filedialog
import RealTIme

root = tkinter.Tk()
root.title = "动作识别"
root.geometry("800x600")

filepath = None

def open_file():
    global filepath
    filepath = filedialog.askopenfilename()
    print(filepath)
    #cap = cv2.VideoCapture(filepath)
    os.system(f"python RealTIme.py --data_type video --data_path {filepath}")



def camera():
    cap = cv2.VideoCapture(0)
    predict.predict(cap)


Live_stream_btn = tkinter.Button(root, text = "摄像头实时检测", height= 5, width= 20 , font="宋体,25")
Live_stream_btn.place(x=50 , y = 50)
Live_stream_btn.bind("<ButtonPress>", lambda event: os.system("python RealTIme.py"))

Video_open_btn = tkinter.Button(root, text = "导入视频", height= 5, width= 20 , font="宋体,25")
Video_open_btn.place(x=50 , y = 300)
Video_open_btn.bind("<ButtonPress>", lambda event: open_file())

root.mainloop()
