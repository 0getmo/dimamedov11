"""
Модуль фильтров для обработки видео
Содержит все фильтры и эффекты компьютерного зрения
"""

import numpy as np
import cv2
from typing import Tuple

class VideoFilters:
    """Класс с фильтрами для видео"""
    
    @staticmethod
    def apply_brightness(frame: np.ndarray, brightness: float) -> np.ndarray:
        """Применить яркость"""
        if brightness == 0:
            return frame
        
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 2] = cv2.multiply(hsv[:, :, 2], 1 + brightness / 100.0)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
        return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    @staticmethod
    def apply_contrast(frame: np.ndarray, contrast: float) -> np.ndarray:
        """Применить контрастность"""
        if contrast == 1.0:
            return frame
        
        return cv2.convertScaleAbs(frame, alpha=contrast, beta=0)
    
    @staticmethod
    def apply_saturation(frame: np.ndarray, saturation: float) -> np.ndarray:
        """Применить насыщенность"""
        if saturation == 1.0:
            return frame
        
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = cv2.multiply(hsv[:, :, 1], saturation)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    @staticmethod
    def apply_blur(frame: np.ndarray, kernel_size: int) -> np.ndarray:
        """Применить размытие"""
        if kernel_size <= 0:
            return frame
        
        kernel_size = kernel_size if kernel_size % 2 == 1 else kernel_size + 1
        return cv2.blur(frame, (kernel_size, kernel_size))
    
    @staticmethod
    def apply_gaussian_blur(frame: np.ndarray, strength: float) -> np.ndarray:
        """Применить гауссово размытие"""
        if strength <= 0:
            return frame
        
        kernel_size = int(strength * 2) * 2 + 1
        return cv2.GaussianBlur(frame, (kernel_size, kernel_size), 0)
    
    @staticmethod
    def apply_denoise(frame: np.ndarray, strength: float = 10.0) -> np.ndarray:
        """Шумоподавление (Non-local Means)"""
        if strength <= 0:
            return frame
        
        strength = np.clip(strength, 1, 20)
        return cv2.fastNlMeansDenoisingColored(
            frame, None, h=int(strength), 
            templateWindowSize=7, searchWindowSize=21
        )
    
    @staticmethod
    def apply_grayscale(frame: np.ndarray) -> np.ndarray:
        """Преобразовать в оттенки серого"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    
    @staticmethod
    def apply_edge_detection(frame: np.ndarray) -> np.ndarray:
        """Обнаружение краев (Canny)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    
    @staticmethod
    def apply_bilateral_filter(frame: np.ndarray) -> np.ndarray:
        """Двусторонний фильтр (сохранение границ)"""
        return cv2.bilateralFilter(frame, 9, 75, 75)
    
    @staticmethod
    def apply_histogram_equalization(frame: np.ndarray) -> np.ndarray:
        """Выравнивание гистограммы"""
        if len(frame.shape) == 3:
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            hsv[:, :, 2] = cv2.equalizeHist(hsv[:, :, 2])
            return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        return frame
    
    @staticmethod
    def apply_motion_blur(frame: np.ndarray, size: int = 15) -> np.ndarray:
        """Размытие движения"""
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))
        kernel = kernel / np.sum(kernel)
        return cv2.filter2D(frame, -1, kernel)
    
    @staticmethod
    def detect_faces(frame: np.ndarray) -> np.ndarray:
        """Детектировать лица на видео"""
        # Загружаем классификатор лиц
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        result = frame.copy()
        
        # Рисуем прямоугольники вокруг лиц
        for (x, y, w, h) in faces:
            # Синий прямоугольник
            cv2.rectangle(result, (x, y), (x + w, y + h), (255, 0, 0), 2)
            # Зелёная полоса сверху
            cv2.rectangle(result, (x, y - 25), (x + w, y), (0, 255, 0), -1)
            # Текст с меткой
            cv2.putText(result, 'Face', (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return result
    
    @staticmethod
    def create_heatmap(current_frame: np.ndarray, previous_frame: np.ndarray) -> np.ndarray:
        """Создать тепловую карту движения"""
        if previous_frame is None:
            return current_frame
        
        # Преобразуем в grayscale для сравнения
        curr_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
        prev_gray = cv2.cvtColor(previous_frame, cv2.COLOR_BGR2GRAY)
        
        # Вычисляем разницу между кадрами
        diff = cv2.absdiff(curr_gray, prev_gray)
        
        # Применяем порог для выделения движения
        _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
        
        # Размываем для более гладкого вида
        thresh = cv2.GaussianBlur(thresh, (21, 21), 0)
        
        # Применяем тепловую карту (красный цвет - HOT)
        heatmap = cv2.applyColorMap(thresh, cv2.COLORMAP_HOT)
        
        # Смешиваем с оригинальным кадром (70% оригинал, 30% тепловая карта)
        result = cv2.addWeighted(current_frame, 0.7, heatmap, 0.3, 0)
        
        return result