import cv2
import numpy as np
import mediapipe as mp
from pathlib import Path

class VideoAnalyzer:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

    async def analyze_exercise(self, video_path: str) -> dict:
        """Анализ техники выполнения упражнения"""
        video = cv2.VideoCapture(video_path)
        frames = []
        angles = []
        
        while video.isOpened():
            success, frame = video.read()
            if not success:
                break
                
            # Конвертируем BGR в RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Получаем ключевые точки
            results = self.pose.process(frame_rgb)
            
            if results.pose_landmarks:
                # Анализируем углы и положения суставов
                frame_angles = self._calculate_angles(results.pose_landmarks)
                angles.append(frame_angles)
                
            frames.append(frame)
        
        video.release()
        
        # Анализируем технику на основе собранных данных
        analysis = self._analyze_technique(angles)
        return analysis

    def _calculate_angles(self, landmarks) -> dict:
        """Расчет углов между суставами"""
        # Пример расчета угла в колене
        hip = [landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_HIP].x,
               landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_HIP].y]
        knee = [landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_KNEE].x,
                landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_KNEE].y]
        ankle = [landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_ANKLE].x,
                 landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_ANKLE].y]
        
        angle = self._calculate_angle(hip, knee, ankle)
        return {"knee_angle": angle}

    def _calculate_angle(self, a, b, c) -> float:
        """Расчет угла между тремя точками"""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)
        
        radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
        angle = np.abs(radians*180.0/np.pi)
        
        if angle > 180.0:
            angle = 360-angle
            
        return angle

    def _analyze_technique(self, angles: list) -> dict:
        """Анализ техники на основе собранных данных"""
        # Пример анализа приседания
        knee_angles = [frame["knee_angle"] for frame in angles]
        min_knee_angle = min(knee_angles)
        
        analysis = {
            "depth": "good" if min_knee_angle < 90 else "insufficient",
            "stability": "good" if np.std(knee_angles) < 10 else "needs improvement",
            "symmetry": "good"  # Здесь будет более сложная логика
        }
        
        return analysis 