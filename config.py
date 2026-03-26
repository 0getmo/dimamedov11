import json
import os
from dataclasses import dataclass, asdict
from typing import Dict, Any

@dataclass
class FilterConfig:
    """Конфигурация фильтров"""
    brightness: float = 0.0
    contrast: float = 1.0
    saturation: float = 1.0
    blur_kernel: int = 0
    denoise: bool = False
    denoise_strength: float = 10.0
    grayscale: bool = False
    edge_detection: bool = False
    motion_blur: bool = False
    gaussian_blur_strength: float = 0.0
    bilateral_filter: bool = False
    histogram_equalization: bool = False
    face_detection: bool = False
    heatmap: bool = False

@dataclass
class TrackerConfig:
    """Конфигурация трекера"""
    enabled: bool = True
    max_trackers: int = 10
    redetection_interval: int = 60
    box_size: int = 30
    line_thickness: int = 1
    line_color: tuple = (255, 255, 255)
    show_labels: bool = True
    show_connections: bool = True
    box_lifespan_min: float = 1.5
    box_lifespan_max: float = 2.0

@dataclass
class ProcessingConfig:
    """Конфигурация обработки видео"""
    codec: str = 'libx264'
    audio_codec: str = 'aac'
    fps: float = 30.0
    quality: str = 'medium'
    add_watermark: bool = False
    watermark_text: str = "Processed with VideoCV"

@dataclass
class UIConfig:
    """Конфигурация UI"""
    language: str = 'ru'
    theme: str = 'dark'

class ConfigManager:
    """Менеджер конфигурации приложения"""
    
    def __init__(self, config_file: str = 'settings.json'):
        self.config_file = config_file
        self.filter_config = FilterConfig()
        self.tracker_config = TrackerConfig()
        self.processing_config = ProcessingConfig()
        self.ui_config = UIConfig()
        self.load_config()
    
    def load_config(self):
        """Загрузить конфигурацию из файла"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                if 'filters' in data:
                    self.filter_config = FilterConfig(**data['filters'])
                if 'tracker' in data:
                    self.tracker_config = TrackerConfig(**data['tracker'])
                if 'processing' in data:
                    self.processing_config = ProcessingConfig(**data['processing'])
                if 'ui' in data:
                    self.ui_config = UIConfig(**data['ui'])
                    
                print("✓ Конфигурация загружена успешно")
            except Exception as e:
                print(f"⚠ Ошибка при загрузке конфигурации: {e}")
    
    def save_config(self):
        """Сохранить текущую конфигурацию в файл"""
        try:
            data = {
                'filters': asdict(self.filter_config),
                'tracker': asdict(self.tracker_config),
                'processing': asdict(self.processing_config),
                'ui': asdict(self.ui_config)
            }
            
            if isinstance(data['tracker']['line_color'], tuple):
                data['tracker']['line_color'] = list(data['tracker']['line_color'])
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print("✓ Конфигурация сохранена успешно")
            return True
        except Exception as e:
            print(f"✗ Ошибка при сохранении конфигурации: {e}")
            return False
    
    def reset_to_defaults(self):
        """Сбросить все настройки на значения по умолчанию"""
        self.filter_config = FilterConfig()
        self.tracker_config = TrackerConfig()
        self.processing_config = ProcessingConfig()
        self.ui_config = UIConfig()