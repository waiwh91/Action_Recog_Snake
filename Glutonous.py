import predict
import random
import sys
import time
import pygame
from pygame.locals import *
from collections import deque
from unittest import mock
import cv2
import numpy as np
import time
import joblib
import poseembedding as pe  # 姿态关键点编码模块
import mediapipe as mp
from picamera2 import Picamera2
#from picamera.array import PiRGBArray
import threading

global directions

directions = 0

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 480
SIZE = 20


def print_text(screen, font, x, y, text, fcolor=(255, 255, 255)):
    imgText = font.render(text, True, fcolor)
    screen.blit(imgText, (x, y))


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('贪吃蛇')
    light = (100, 100, 100)  # 蛇的颜色
    dark = (200, 200, 200)  # 食物颜色

    font1 = pygame.font.SysFont('SimHei', 24)  # 得分的字体
    font2 = pygame.font.Font(None, 72)  # GAME OVER 的字体
    red = (200, 30, 30)  # GAME OVER 的字体颜色
    fwidth, fheight = font2.size('GAME OVER')
    line_width = 1  # 网格线宽度
    black = (0, 0, 0)  # 网格线颜色
    bgcolor = (40, 40, 60)  # 背景色
    # 方向，起始向右
    pos_x = 1
    pos_y = 0
    # 如果蛇正在向右移动，那么快速点击向下向左，由于程序刷新没那么快，向下事件会被向左覆盖掉，导致蛇后退，直接GAME OVER
    # b 变量就是用于防止这种情况的发生
    b = True
    # 范围
    scope_x = (0, SCREEN_WIDTH // SIZE - 1)
    scope_y = (2, SCREEN_HEIGHT // SIZE - 1)
    # 蛇
    snake = deque()
    # 食物
    food_x = 0
    food_y = 0

    # 初始化蛇
    def _init_snake():
        nonlocal snake
        snake.clear()
        snake.append((2, scope_y[0]))
        snake.append((1, scope_y[0]))
        snake.append((0, scope_y[0]))

    # 食物
    def _create_food():
        nonlocal food_x, food_y
        food_x = random.randint(scope_x[0], scope_x[1])
        food_y = random.randint(scope_y[0], scope_y[1])
        while (food_x, food_y) in snake:
            # 为了防止食物出到蛇身上
            food_x = random.randint(scope_x[0], scope_x[1])
            food_y = random.randint(scope_y[0], scope_y[1])

    _init_snake()
    _create_food()
    game_over = True
    start = False  # 是否开始，当start = True，game_over = True 时，才显示 GAME OVER
    score = 0  # 得分
    orispeed = 0.5  # 原始速度
    speed = orispeed
    last_move_time = None
    pause = False  # 暂停

    while True:

        for event in pygame.event.get():
            if event.type == QUIT:
                sys.exit()
            elif event.type == KEYDOWN:
                if event.key == K_RETURN:
                    if game_over:
                        start = True
                        game_over = False
                        b = True
                        _init_snake()
                        _create_food()
                        pos_x = 1
                        pos_y = 0
                        # 得分
                        score = 0
                        last_move_time = time.time()
                elif event.key == K_SPACE:
                    if not game_over:
                        pause = not pause
                elif event.key in (K_w, K_UP):
                    # 这个判断是为了防止蛇向上移时按了向下键，导致直接 GAME OVER
                    if b and not pos_y:
                        pos_x = 0
                        pos_y = -1
                        b = False
                elif event.key in (K_s, K_DOWN):
                    if b and not pos_y:
                        pos_x = 0
                        pos_y = 1
                        b = False
                elif event.key in (K_a, K_LEFT):
                    if b and not pos_x:
                        pos_x = -1
                        pos_y = 0
                        b = False
                elif event.key in (K_d, K_RIGHT):
                    if b and not pos_x:
                        pos_x = 1
                        pos_y = 0
                        b = False

        print(directions)

        if directions == 3:
            if b and not pos_y:
                pos_x = 0
                pos_y = 1
                b = False

        if directions == 1:
            if b and not pos_x:
                pos_x = 1
                pos_y = 0
                b = False

        if directions == 0:
            if b and not pos_x:
                pos_x = -1
                pos_y = 0
                b = False

        if directions == 2:
            # 这个判断是为了防止蛇向上移时按了向下键，导致直接 GAME OVER
            if b and not pos_y:
                pos_x = 0
                pos_y = -1
                b = False


        # 填充背景色
        screen.fill(bgcolor)
        # 画网格线 竖线
        for x in range(SIZE, SCREEN_WIDTH, SIZE):
            pygame.draw.line(screen, black, (x, scope_y[0] * SIZE), (x, SCREEN_HEIGHT), line_width)
        # 画网格线 横线
        for y in range(scope_y[0] * SIZE, SCREEN_HEIGHT, SIZE):
            pygame.draw.line(screen, black, (0, y), (SCREEN_WIDTH, y), line_width)
        if game_over:
            if start:
                print_text(screen, font2, (SCREEN_WIDTH - fwidth) // 2, (SCREEN_HEIGHT - fheight) // 2, 'GAME OVER',
                           red)
        else:
            curTime = time.time()
            if curTime - last_move_time > speed:
                if not pause:
                    b = True
                    last_move_time = curTime
                    next_s = (snake[0][0] + pos_x, snake[0][1] + pos_y)
                    if next_s[0] == food_x and next_s[1] == food_y:
                        # 吃到了食物
                        _create_food()
                        snake.appendleft(next_s)
                        score += 10
                        speed = orispeed - 0.03 * (score // 100)
                    else:
                        if scope_x[0] <= next_s[0] <= scope_x[1] and scope_y[0] <= next_s[1] <= scope_y[1] \
                                and next_s not in snake:
                            snake.appendleft(next_s)
                            snake.pop()
                        else:
                            game_over = True

        # 画食物
        if not game_over:
            # 避免 GAME OVER 的时候把 GAME OVER 的字给遮住了
            pygame.draw.rect(screen, light, (food_x * SIZE, food_y * SIZE, SIZE, SIZE), 0)

        # 画蛇
        for s in snake:
            pygame.draw.rect(screen, dark, (s[0] * SIZE + line_width, s[1] * SIZE + line_width,
                                            SIZE - line_width * 2, SIZE - line_width * 2), 0)
        print_text(screen, font1, 30, 7, f'速度: {score // 100}')
        print_text(screen, font1, 450, 7, f'得分: {score}')
        pygame.display.update()


def predict():
    # 导入模型
    #cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
    picam2 = Picamera2()
    config = picam2.create_preview_configuration(main= {"size": (480, 320)}, lores = {"size": (480, 320)}, display = "lores", buffer_count = 3, queue = False)
    picam2.configure(config)

    picam2.set_controls({"ExposureTime": 10000, "AnalogueGain": 5}) #Shutter time and analogue signal boost
    picam2.start()
    
    pose_knn = joblib.load("models/default.joblib")

    mp_drawing = mp.solutions.drawing_utils  # 画图
    mp_drawing_styles = mp.solutions.drawing_styles  # 渲染风格
    mp_pose = mp.solutions.pose  # 姿势识别
    prevTime = 0
    # 人体姿势关键点位
    keyPoint = [
        "nose",
        "left_eye_inner",
        "left_eye",
        "left_eye_outer",
        "right_eye_inner",
        "right_eye",
        "right_eye_outer",
        "left_ear",
        "right_ear",
        "mouth_left",
        "mouth_right",
        "left_shoulder",
        "right_shoulder",
        "left_elbow",
        "right_elbow",
        "left_wrist",
        "right_wrist",
        "left_pinky",
        "right_pinky",
        "left_index",
        "right_index",
        "left_thumb",
        "right_thumb",
        "left_hip",
        "right_hip",
        "left_knee",
        "right_knee",
        "left_ankle",
        "right_ankle",
        "left_heel",
        "right_heel",
        "left_foot_index",
        "right_foot_index"
    ]
    # 人体姿势关键坐标（一个点位:(x,y,z)
    keyXYZ = [
        "nose_x",
        "nose_y",
        "nose_z",
        "left_eye_inner_x",
        "left_eye_inner_y",
        "left_eye_inner_z",
        "left_eye_x",
        "left_eye_y",
        "left_eye_z",
        "left_eye_outer_x",
        "left_eye_outer_y",
        "left_eye_outer_z",
        "right_eye_inner_x",
        "right_eye_inner_y",
        "right_eye_inner_z",
        "right_eye_x",
        "right_eye_y",
        "right_eye_z",
        "right_eye_outer_x",
        "right_eye_outer_y",
        "right_eye_outer_z",
        "left_ear_x",
        "left_ear_y",
        "left_ear_z",
        "right_ear_x",
        "right_ear_y",
        "right_ear_z",
        "mouth_left_x",
        "mouth_left_y",
        "mouth_left_z",
        "mouth_right_x",
        "mouth_right_y",
        "mouth_right_z",
        "left_shoulder_x",
        "left_shoulder_y",
        "left_shoulder_z",
        "right_shoulder_x",
        "right_shoulder_y",
        "right_shoulder_z",
        "left_elbow_x",
        "left_elbow_y",
        "left_elbow_z",
        "right_elbow_x",
        "right_elbow_y",
        "right_elbow_z",
        "left_wrist_x",
        "left_wrist_y",
        "left_wrist_z",
        "right_wrist_x",
        "right_wrist_y",
        "right_wrist_z",
        "left_pinky_x",
        "left_pinky_y",
        "left_pinky_z",
        "right_pinky_x",
        "right_pinky_y",
        "right_pinky_z",
        "left_index_x",
        "left_index_y",
        "left_index_z",
        "right_index_x",
        "right_index_y",
        "right_index_z",
        "left_thumb_x",
        "left_thumb_y",
        "left_thumb_z",
        "right_thumb_x",
        "right_thumb_y",
        "right_thumb_z",
        "left_hip_x",
        "left_hip_y",
        "left_hip_z",
        "right_hip_x",
        "right_hip_y",
        "right_hip_z",
        "left_knee_x",
        "left_knee_y",
        "left_knee_z",
        "right_knee_x",
        "right_knee_y",
        "right_knee_z",
        "left_ankle_x",
        "left_ankle_y",
        "left_ankle_z",
        "right_ankle_x",
        "right_ankle_y",
        "right_ankle_z",
        "left_heel_x",
        "left_heel_y",
        "left_heel_z",
        "right_heel_x",
        "right_heel_y",
        "right_heel_z",
        "left_foot_index_x",
        "left_foot_index_y",
        "left_foot_index_z",
        "right_foot_index_x",
        "right_foot_index_y",
        "right_foot_index_z"
    ]
    print(f'keyPoint: {len(keyPoint)}')
    print(f'keyXYZ: {len(keyXYZ)}')

    res_point = []
    poe = pe.FullBodyPoseEmbedder()
    p_landmarks = []

    # cap = cv2.VideoCapture(0)

    with mp_pose.Pose(
            static_image_mode=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5) as pose:
        while True:
            
    
            cap = picam2.capture_array()
            #success, image = cap.read()
            image = cap
            image = cv2.flip(image, 1)
            # cv2.imwrite('res.png', image)
            #if not success:
            #    print("Ignoring empty camera frame.")
            #    continue
            image.flags.writeable = False
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = pose.process(image)
            if results.pose_landmarks:
                for index, landmarks in enumerate(results.pose_landmarks.landmark):
                    # print(index, landmarks.x, landmarks.y, landmarks.z)
                    res_point.append(landmarks.x)
                    res_point.append(landmarks.y)
                    res_point.append(landmarks.z)
                # print(res_point)
                shape1 = int(len(res_point) / len(keyXYZ))
                res_point = np.array(res_point).reshape(33, 3)
                marks = poe(res_point)
                marks = marks.reshape(shape1, len(keyXYZ))
                pred = pose_knn.predict(marks)

                global directions
                directions = pred

                # print(directions)

                # print(f'score: {pred}')
                # print(pred, pose_knn.predict_proba(marks))
                res_point = []
                colors = [(245, 117, 16), (117, 245, 16), (16, 117, 245), (118, 25, 124)]
                if pred == 0:
                    cv2.putText(image, "LeftUp", (5, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.5, colors[0], 2, cv2.LINE_AA)
                elif pred == 1:
                    cv2.putText(image, "RightUp", (5, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.5, colors[1], 2, cv2.LINE_AA)
                elif pred == 2:
                    cv2.putText(image, "Open", (5, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.5, colors[2], 2, cv2.LINE_AA)
                elif pred == 3:
                    cv2.putText(image, "Close", (5, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.5, colors[2], 2, cv2.LINE_AA)
                elif pred == 4:
                    cv2.putText(image, "Stand", (5, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.5, colors[2], 2, cv2.LINE_AA)
                else:
                    cv2.putText(image, "nothing", (5, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.5, colors[3], 2, cv2.LINE_AA)

            # 画关键点
            # Draw the pose annotation on the image.
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style())

            # FPS
            currTime = time.time()
            fps = 1 / (currTime - prevTime)
            prevTime = currTime
            cv2.putText(image, f'fps: {int(fps)}', (500, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (120, 117, 255), 2,
                        cv2.LINE_AA)
            cv2.putText(image, f'exit:esc', (500, 90), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (245, 120, 117), 2, cv2.LINE_AA)

            # Flip the image horizontally for a selfie-view display.
            # cv2.imshow('MediaPipe Pose', cv2.flip(image, 1))
            cv2.namedWindow("ediaPipe Pose", cv2.WINDOW_NORMAL)
            cv2.resizeWindow("Resized_Window", 480, 320) 
            cv2.imshow('MediaPipe Pose', image)
            if cv2.waitKey(1) & 0xFF == 27:
                break
    cap.release()


task1 = threading.Thread(target=main)
task2 = threading.Thread(target=predict)

task1.start()
task2.start()
