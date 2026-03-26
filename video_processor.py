"""
Модуль обработки видео
Основной класс для загрузки, обработки и сохранения видео
"""

import cv2
import numpy as np
from pathlib import Path
from filters import VideoFilters
from tracker import ObjectTracker
from config import ConfigManager
import os

class VideoProcessor:
    """Класс для обработки видео"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.current_video_path = None
        self.video_info = None
        self.cap = None
        self.prev_frame = None
        self.tracker = ObjectTracker(config.tracker_config)
    
    def load_video(self, file_path: str) -> bool:
        """Загрузить видео"""
        if not os.path.exists(file_path):
            print(f"✗ Файл не найден: {file_path}")
            return False
        
        self.cap = cv2.VideoCapture(file_path)
        
        if not self.cap.isOpened():
            print(f"✗ Не удалось открыть видео: {file_path}")
            return False
        
        self.current_video_path = file_path
        
        # Получаем информацию о видео
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        file_size = os.path.getsize(file_path) / (1024 * 1024)
        
        self.video_info = {
            'width': width,
            'height': height,
            'fps': fps,
            'total_frames': total_frames,
            'duration': duration,
            'file_size': file_size
        }
        
        print(f"✓ Видео загружено: {file_path}")
        print(f"  Разрешение: {width}x{height}")
        print(f"  FPS: {fps:.1f}")
        print(f"  Длительность: {duration:.1f}s")
        
        return True
    
    def get_preview_frame(self, position: float) -> np.ndarray:
        """Получить кадр для предпросмотра"""
        if not self.cap:
            return None
        
        try:
            frame_index = int(position * self.video_info['total_frames'])
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            ret, frame = self.cap.read()
            
            if ret:
                return self.apply_filters_to_frame(frame, frame_index)
            
        except Exception as e:
            print(f"✗ Ошибка при получении preview: {e}")
        
        return None
    
    def apply_filters_to_frame(self, frame: np.ndarray, frame_index: int) -> np.ndarray:
        """Применить фильтры к кадру"""
        
        # Brightness
        if self.config.filter_config.brightness != 0:
            frame = VideoFilters.apply_brightness(frame, self.config.filter_config.brightness)
        
        # Contrast
        if self.config.filter_config.contrast != 1.0:
            frame = VideoFilters.apply_contrast(frame, self.config.filter_config.contrast)
        
        # Saturation
        if self.config.filter_config.saturation != 1.0:
            frame = VideoFilters.apply_saturation(frame, self.config.filter_config.saturation)
        
        # Blur Kernel
        if self.config.filter_config.blur_kernel > 0:
            frame = VideoFilters.apply_blur(frame, self.config.filter_config.blur_kernel)
        
        # Gaussian Blur
        if self.config.filter_config.gaussian_blur_strength > 0:
            frame = VideoFilters.apply_gaussian_blur(frame, self.config.filter_config.gaussian_blur_strength)
        
        # Denoise
        if self.config.filter_config.denoise:
            frame = VideoFilters.apply_denoise(frame, self.config.filter_config.denoise_strength)
        
        # Grayscale
        if self.config.filter_config.grayscale:
            frame = VideoFilters.apply_grayscale(frame)
        
        # Edge Detection
        if self.config.filter_config.edge_detection:
            frame = VideoFilters.apply_edge_detection(frame)
        
        # Bilateral Filter
        if self.config.filter_config.bilateral_filter:
            frame = VideoFilters.apply_bilateral_filter(frame)
        
        # Histogram Equalization
        if self.config.filter_config.histogram_equalization:
            frame = VideoFilters.apply_histogram_equalization(frame)
        
        # Motion Blur
        if self.config.filter_config.motion_blur:
            frame = VideoFilters.apply_motion_blur(frame)
        
        # Детектирование лиц
        if self.config.filter_config.face_detection:
            frame = VideoFilters.detect_faces(frame)
        
        # Тепловая карта движения
        if self.config.filter_config.heatmap:
            frame = VideoFilters.create_heatmap(frame, self.prev_frame)
            self.prev_frame = frame.copy()
        else:
            self.prev_frame = frame.copy()
        
        # Tracker
        if self.config.tracker_config.enabled:
            frame = self.tracker.update_and_draw(frame, frame_index)
        
        return frame
    
    def process_video(self, output_path: str, progress_callback=None) -> bool:
        """Обработать видео"""
        if not self.cap:
            print("✗ Видео не загружено")
            return False
        
        try:
            # Сбрасываем позицию на начало
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.prev_frame = None
            
            # Получаем параметры видео
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Создаём writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            frame_index = 0
            
            print(f"🎬 Обработка видео...")
            
            while True:
                ret, frame = self.cap.read()
                
                if not ret:
                    break
                
                # Применяем фильтры
                processed_frame = self.apply_filters_to_frame(frame, frame_index)
                
                # Пишем кадр
                out.write(processed_frame)
                
                # Обновляем прогресс
                if progress_callback:
                    progress = (frame_index / total_frames) * 100
                    progress_callback(progress)
                
                frame_index += 1
            
            # Закрываем writer
            out.release()
            
            print(f"✓ Видео сохранено: {output_path}")
            return True
        
        except Exception as e:
            print(f"✗ Ошибка при обработке видео: {e}")
            return False
    
    def __del__(self):
        """Очистка ресурсов"""
        if self.cap:
            self.cap.release()