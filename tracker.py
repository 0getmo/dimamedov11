"""
Модуль отслеживания объектов
Содержит класс для отслеживания и рисования объектов на видео
"""

import cv2
import numpy as np
from config import TrackerConfig

class ObjectTracker:
    """Класс для отслеживания объектов"""
    
    def __init__(self, config: TrackerConfig):
        self.config = config
        self.trackers = []
        self.next_id = 0
        self.frame_count = 0
    
    def update_and_draw(self, frame: np.ndarray, frame_index: int) -> np.ndarray:
        """Обновить трекеры и нарисовать результаты"""
        
        if not self.config.enabled:
            return frame
        
        self.frame_count += 1
        
        # Детектируем новые объекты каждые N кадров
        if self.frame_count % self.config.redetection_interval == 0:
            self._detect_new_objects(frame)
        
        # Обновляем существующие трекеры
        self._update_trackers(frame)
        
        # Рисуем трекеры
        result = self._draw_trackers(frame)
        
        return result
    
    def _detect_new_objects(self, frame: np.ndarray):
        """Детектировать новые объекты (Good Features to Track)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Находим углы
        corners = cv2.goodFeaturesToTrack(
            gray,
            maxCorners=self.config.max_trackers,
            qualityLevel=0.01,
            minDistance=30
        )
        
        if corners is not None:
            for corner in corners:
                x, y = corner[0]
                
                # Проверяем не близко ли к существующему трекеру
                is_new = True
                for tracker in self.trackers:
                    if tracker['active']:
                        dist = np.sqrt((tracker['x'] - x)**2 + (tracker['y'] - y)**2)
                        if dist < 50:
                            is_new = False
                            break
                
                if is_new and len(self.trackers) < self.config.max_trackers:
                    self.trackers.append({
                        'id': self.next_id,
                        'x': float(x),
                        'y': float(y),
                        'active': True,
                        'age': 0,
                        'history': [(float(x), float(y))]
                    })
                    self.next_id += 1
    
    def _update_trackers(self, frame: np.ndarray):
        """Обновить позиции трекеров с помощью оптического потока"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        for tracker in self.trackers:
            if not tracker['active']:
                continue
            
            # Луковиц Lucas-Kanade
            prev_point = np.array([[[tracker['x'], tracker['y']]]], dtype=np.float32)
            
            # Для простоты используем детектирование лиц повторно
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            found = False
            for (x, y, w, h) in faces:
                # Проверяем если лицо рядом с текущей позицией
                face_center_x = x + w // 2
                face_center_y = y + h // 2
                
                dist = np.sqrt(
                    (tracker['x'] - face_center_x)**2 + 
                    (tracker['y'] - face_center_y)**2
                )
                
                if dist < 100:  # Если близко
                    tracker['x'] = float(face_center_x)
                    tracker['y'] = float(face_center_y)
                    tracker['age'] += 1
                    tracker['history'].append((tracker['x'], tracker['y']))
                    found = True
                    break
            
            if not found:
                tracker['age'] -= 1
                if tracker['age'] < 0:
                    tracker['active'] = False
    
    def _draw_trackers(self, frame: np.ndarray) -> np.ndarray:
        """Нарисовать трекеры на кадре"""
        result = frame.copy()
        
        for tracker in self.trackers:
            if not tracker['active']:
                continue
            
            x, y = int(tracker['x']), int(tracker['y'])
            box_size = self.config.box_size
            
            # Рисуем прямоугольник
            cv2.rectangle(
                result,
                (x - box_size, y - box_size),
                (x + box_size, y + box_size),
                self.config.line_color,
                self.config.line_thickness
            )
            
            # Рисуем ID
            if self.config.show_labels:
                cv2.putText(
                    result,
                    f"ID:{tracker['id']}",
                    (x - box_size, y - box_size - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    self.config.line_color,
                    2
                )
            
            # Рисуем траекторию
            if self.config.show_connections and len(tracker['history']) > 1:
                history = tracker['history']
                for i in range(len(history) - 1):
                    pt1 = (int(history[i][0]), int(history[i][1]))
                    pt2 = (int(history[i + 1][0]), int(history[i + 1][1]))
                    cv2.line(result, pt1, pt2, self.config.line_color, 1)
        
        return result