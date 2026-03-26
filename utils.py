import cv2
import os
from typing import Dict, Any

def get_video_info(video_path: str) -> Dict[str, Any]:
    """Получить информацию о видеофайле"""
    cap = cv2.VideoCapture(video_path)
    
    info = {
        'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'fps': cap.get(cv2.CAP_PROP_FPS),
        'total_frames': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        'file_size': os.path.getsize(video_path) / (1024 * 1024),
    }
    
    info['duration'] = info['total_frames'] / info['fps']
    cap.release()
    return info

def format_time(seconds: float) -> str:
    """Форматировать время в MM:SS или HH:MM:SS"""
    if seconds < 0:
        return "00:00"
    
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"

def get_output_filename(input_path: str, suffix: str = "_processed") -> str:
    """Генерировать имя выходного файла"""
    base, ext = os.path.splitext(input_path)
    return f"{base}{suffix}{ext}"

def is_video_file(file_path: str) -> bool:
    """Проверить, является ли файл видеофайлом"""
    supported_formats = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm', '.m4v'}
    _, ext = os.path.splitext(file_path)
    return ext.lower() in supported_formats