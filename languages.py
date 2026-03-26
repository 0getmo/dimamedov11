"""
Система многоязычности для VideoCV
Поддержка русского и английского языков
"""

TRANSLATIONS = {
    'ru': {
        # Главное окно
        'title': 'VideoCV - Обработка видео',
        'app_name': 'VideoCV',
        
        # Левая панель
        'no_video': 'Видео не загружено',
        'preview': 'Предпросмотр',
        'position': 'Позиция:',
        'load_video': '📂 Загрузить видео',
        'start_processing': '▶ Начать обработку',
        'cancel': '⏹ Отменить',
        'resolution': 'Разрешение',
        'fps': 'FPS',
        'duration': 'Длительность',
        'size': 'Размер',
        'status_ready': 'Статус: готов',
        'status_processing': 'Статус: обработка...',
        'status_done': 'Статус: готово ✓',
        'status_error': 'Статус: ошибка',
        
        # Табы
        'filters': '🎨 Фильтры',
        'tracking': '👁 Отслеживание',
        'settings': '⚙ Настройки',
        'help': '❓ Справка',
        
        # Фильтры
        'brightness': 'Яркость',
        'contrast': 'Контрастность',
        'saturation': 'Насыщенность',
        'blur': 'Размытие',
        'gaussian_blur': 'Гауссово размытие',
        'denoise': 'Шумоподавление',
        'grayscale': 'Оттенки серого',
        'edge_detection': 'Обнаружение краев',
        'bilateral_filter': 'Двусторонний фильтр',
        'histogram': 'Выравнивание гистограммы',
        'motion_blur': 'Размытие движения',
        
        # Трекинг
        'enable_tracker': 'Включить отслеживание',
        'max_objects': 'Макс объектов',
        'box_size': 'Размер бокса',
        'show_labels': 'Показывать метки',
        
        # Настройки
        'language': 'Язык',
        'theme': 'Тема',
        'dark_theme': 'Тёмная',
        'light_theme': 'Светлая',
        'save_settings': '💾 Сохранить',
        'reset_settings': '↻ Сбросить',
        
        # Кнопки
        'apply': 'Применить',
        'reset': 'Сбр��сить',
        'close': 'Закрыть',
        
        # Сообщения
        'success': 'Успех!',
        'error': 'Ошибка',
        'video_saved': 'Видео сохранено в:',
        'failed_to_process': 'Ошибка при обработке видео',
        'settings_saved': 'Настройки сохранены!',
        
        # Справка
        'help_title': 'Справка',
        'step_1': '1. Загрузите видео кнопкой "Загрузить видео"',
        'step_2': '2. Выберите фильтры в левой панели',
        'step_3': '3. Смотрите preview при изменении',
        'step_4': '4. Нажмите "Начать обработку"',
    },
    
    'en': {
        # Main window
        'title': 'VideoCV - Video Processing',
        'app_name': 'VideoCV',
        
        # Left panel
        'no_video': 'No video loaded',
        'preview': 'Preview',
        'position': 'Position:',
        'load_video': '📂 Load Video',
        'start_processing': '▶ Start Processing',
        'cancel': '⏹ Cancel',
        'resolution': 'Resolution',
        'fps': 'FPS',
        'duration': 'Duration',
        'size': 'Size',
        'status_ready': 'Status: Ready',
        'status_processing': 'Status: Processing...',
        'status_done': 'Status: Done ✓',
        'status_error': 'Status: Error',
        
        # Tabs
        'filters': '🎨 Filters',
        'tracking': '👁 Tracking',
        'settings': '⚙ Settings',
        'help': '❓ Help',
        
        # Filters
        'brightness': 'Brightness',
        'contrast': 'Contrast',
        'saturation': 'Saturation',
        'blur': 'Blur',
        'gaussian_blur': 'Gaussian Blur',
        'denoise': 'Denoise',
        'grayscale': 'Grayscale',
        'edge_detection': 'Edge Detection',
        'bilateral_filter': 'Bilateral Filter',
        'histogram': 'Histogram Equalization',
        'motion_blur': 'Motion Blur',
        
        # Tracking
        'enable_tracker': 'Enable Tracker',
        'max_objects': 'Max Objects',
        'box_size': 'Box Size',
        'show_labels': 'Show Labels',
        
        # Settings
        'language': 'Language',
        'theme': 'Theme',
        'dark_theme': 'Dark',
        'light_theme': 'Light',
        'save_settings': '💾 Save',
        'reset_settings': '↻ Reset',
        
        # Buttons
        'apply': 'Apply',
        'reset': 'Reset',
        'close': 'Close',
        
        # Messages
        'success': 'Success!',
        'error': 'Error',
        'video_saved': 'Video saved to:',
        'failed_to_process': 'Failed to process video',
        'settings_saved': 'Settings saved!',
        
        # Help
        'help_title': 'Help',
        'step_1': '1. Load a video using "Load Video" button',
        'step_2': '2. Select filters in the left panel',
        'step_3': '3. Watch preview when changing settings',
        'step_4': '4. Click "Start Processing"',
    }
}

class LanguageManager:
    """Менеджер языков"""
    
    def __init__(self, language='ru'):
        self.language = language if language in TRANSLATIONS else 'ru'
        self.translations = TRANSLATIONS[self.language]
    
    def set_language(self, language):
        """Установить язык"""
        if language in TRANSLATIONS:
            self.language = language
            self.translations = TRANSLATIONS[self.language]
            return True
        return False
    
    def get(self, key):
        """Получить перевод"""
        return self.translations.get(key, key)
    
    def __call__(self, key):
        """Позволяет использовать lang('key')"""
        return self.get(key)