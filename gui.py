import sys
import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSlider, QSpinBox, QDoubleSpinBox, QCheckBox, QFileDialog, QTabWidget,
    QComboBox, QProgressBar, QMessageBox, QGroupBox, QGridLayout, QTextEdit,
    QScrollArea, QLineEdit, QRadioButton, QApplication
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QPixmap, QImage, QFont, QCursor
import numpy as np
import cv2

from config import ConfigManager
from video_processor import VideoProcessor
from languages import LanguageManager
from utils import get_output_filename, is_video_file, format_time

class ProcessingThread(QThread):
    """Поток для обработки видео"""
    progress = pyqtSignal(float)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, processor: VideoProcessor, output_path: str):
        super().__init__()
        self.processor = processor
        self.output_path = output_path
    
    def run(self):
        success = self.processor.process_video(self.output_path, self.progress.emit)
        self.finished.emit(success, self.output_path if success else "")

class VideoProcessingApp(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        
        self.config_manager = ConfigManager()
        self.lang_manager = LanguageManager(self.config_manager.ui_config.language)
        self.processor = VideoProcessor(self.config_manager)
        self.processing_thread = None
        
        self.setWindowTitle(self.lang_manager('title'))
        self.setGeometry(50, 50, 1600, 900)
        
        self.init_ui()
        self.apply_stylesheet()
        self.update_language_all()
    
    def init_ui(self):
        """Инициализировать UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout()
        left_panel = self.create_left_panel()
        right_panel = self.create_right_panel()
        
        main_layout.addWidget(left_panel, 2)
        main_layout.addWidget(right_panel, 3)
        
        central_widget.setLayout(main_layout)
    
    def create_left_panel(self) -> QWidget:
        """Создать левую панель"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        self.title_label = QLabel("🎬 Video Processing")
        self.title_label.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(self.title_label)
        
        self.video_info_label = QLabel("No video loaded")
        self.video_info_label.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(self.video_info_label)
        
        self.preview_label = QLabel()
        self.preview_label.setMinimumSize(400, 300)
        self.preview_label.setStyleSheet("background-color: #222; border: 2px solid #444;")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setText("Preview")
        layout.addWidget(self.preview_label)
        
        preview_scale_layout = QHBoxLayout()
        self.position_label = QLabel("Position:")
        preview_scale_layout.addWidget(self.position_label)
        
        self.preview_slider = QSlider(Qt.Horizontal)
        self.preview_slider.setMinimum(0)
        self.preview_slider.setMaximum(100)
        self.preview_slider.setValue(0)
        self.preview_slider.sliderMoved.connect(self.update_preview)
        preview_scale_layout.addWidget(self.preview_slider)
        
        layout.addLayout(preview_scale_layout)
        
        button_layout = QVBoxLayout()
        
        self.load_button = QPushButton("📂 Load Video")
        self.load_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px; font-weight: bold;")
        self.load_button.clicked.connect(self.load_video)
        button_layout.addWidget(self.load_button)
        
        self.process_button = QPushButton("▶ Start Processing")
        self.process_button.setStyleSheet("background-color: #2196F3; color: white; padding: 8px; font-weight: bold;")
        self.process_button.clicked.connect(self.start_processing)
        self.process_button.setEnabled(False)
        button_layout.addWidget(self.process_button)
        
        self.cancel_button = QPushButton("⏹ Cancel")
        self.cancel_button.setStyleSheet("background-color: #f44336; color: white; padding: 8px; font-weight: bold;")
        self.cancel_button.clicked.connect(self.cancel_processing)
        self.cancel_button.setEnabled(False)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Status: Ready")
        self.status_label.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_right_panel(self) -> QWidget:
        """Создать правую панель с табами"""
        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_filters_tab(), "🎨 Filters")
        self.tabs.addTab(self.create_tracker_tab(), "👁 Tracking")
        self.tabs.addTab(self.create_settings_tab(), "⚙ Settings")
        return self.tabs
    
    def create_filters_tab(self) -> QWidget:
        """Таб с фильтрами"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout()
        
        # Brightness
        brightness_layout = QHBoxLayout()
        brightness_layout.addWidget(QLabel("Brightness:"))
        brightness_slider = QSlider(Qt.Horizontal)
        brightness_slider.setMinimum(-100)
        brightness_slider.setMaximum(100)
        brightness_slider.setValue(int(self.config_manager.filter_config.brightness))
        brightness_slider.valueChanged.connect(
            lambda v: setattr(self.config_manager.filter_config, 'brightness', float(v))
        )
        brightness_slider.valueChanged.connect(self.update_preview)
        brightness_layout.addWidget(brightness_slider)
        brightness_val = QLabel("0")
        brightness_slider.valueChanged.connect(lambda v: brightness_val.setText(str(v)))
        brightness_layout.addWidget(brightness_val)
        scroll_layout.addLayout(brightness_layout)
        
        # Contrast
        contrast_layout = QHBoxLayout()
        contrast_layout.addWidget(QLabel("Contrast:"))
        contrast_slider = QSlider(Qt.Horizontal)
        contrast_slider.setMinimum(50)
        contrast_slider.setMaximum(300)
        contrast_slider.setValue(int(self.config_manager.filter_config.contrast * 100))
        contrast_slider.valueChanged.connect(
            lambda v: setattr(self.config_manager.filter_config, 'contrast', v / 100.0)
        )
        contrast_slider.valueChanged.connect(self.update_preview)
        contrast_layout.addWidget(contrast_slider)
        contrast_val = QLabel("1.0")
        contrast_slider.valueChanged.connect(lambda v: contrast_val.setText(f"{v/100:.2f}"))
        contrast_layout.addWidget(contrast_val)
        scroll_layout.addLayout(contrast_layout)
        
        # Saturation
        saturation_layout = QHBoxLayout()
        saturation_layout.addWidget(QLabel("Saturation:"))
        saturation_slider = QSlider(Qt.Horizontal)
        saturation_slider.setMinimum(0)
        saturation_slider.setMaximum(200)
        saturation_slider.setValue(int(self.config_manager.filter_config.saturation * 100))
        saturation_slider.valueChanged.connect(
            lambda v: setattr(self.config_manager.filter_config, 'saturation', v / 100.0)
        )
        saturation_slider.valueChanged.connect(self.update_preview)
        saturation_layout.addWidget(saturation_slider)
        saturation_val = QLabel("1.0")
        saturation_slider.valueChanged.connect(lambda v: saturation_val.setText(f"{v/100:.2f}"))
        saturation_layout.addWidget(saturation_val)
        scroll_layout.addLayout(saturation_layout)
        
        # Blur Kernel
        blur_layout = QHBoxLayout()
        blur_layout.addWidget(QLabel("Blur kernel:"))
        blur_spinbox = QSpinBox()
        blur_spinbox.setMinimum(0)
        blur_spinbox.setMaximum(51)
        blur_spinbox.setValue(self.config_manager.filter_config.blur_kernel)
        blur_spinbox.valueChanged.connect(
            lambda v: setattr(self.config_manager.filter_config, 'blur_kernel', v)
        )
        blur_spinbox.valueChanged.connect(self.update_preview)
        blur_layout.addWidget(blur_spinbox)
        blur_layout.addStretch()
        scroll_layout.addLayout(blur_layout)
        
        # Gaussian Blur
        gaussian_layout = QHBoxLayout()
        gaussian_layout.addWidget(QLabel("Gaussian blur:"))
        gaussian_slider = QSlider(Qt.Horizontal)
        gaussian_slider.setMinimum(0)
        gaussian_slider.setMaximum(50)
        gaussian_slider.setValue(int(self.config_manager.filter_config.gaussian_blur_strength * 10))
        gaussian_slider.valueChanged.connect(
            lambda v: setattr(self.config_manager.filter_config, 'gaussian_blur_strength', v / 10.0)
        )
        gaussian_slider.valueChanged.connect(self.update_preview)
        gaussian_layout.addWidget(gaussian_slider)
        gaussian_val = QLabel("0.0")
        gaussian_slider.valueChanged.connect(lambda v: gaussian_val.setText(f"{v/10:.1f}"))
        gaussian_layout.addWidget(gaussian_val)
        scroll_layout.addLayout(gaussian_layout)
        
        # Checkboxes
        denoise_cb = QCheckBox("Denoise")
        denoise_cb.setChecked(self.config_manager.filter_config.denoise)
        denoise_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'denoise', bool(state))
        )
        denoise_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(denoise_cb)
        
        grayscale_cb = QCheckBox("Grayscale")
        grayscale_cb.setChecked(self.config_manager.filter_config.grayscale)
        grayscale_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'grayscale', bool(state))
        )
        grayscale_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(grayscale_cb)
        
        edge_cb = QCheckBox("Edge Detection")
        edge_cb.setChecked(self.config_manager.filter_config.edge_detection)
        edge_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'edge_detection', bool(state))
        )
        edge_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(edge_cb)
        
        bilateral_cb = QCheckBox("Bilateral Filter")
        bilateral_cb.setChecked(self.config_manager.filter_config.bilateral_filter)
        bilateral_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'bilateral_filter', bool(state))
        )
        bilateral_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(bilateral_cb)
        
        histogram_cb = QCheckBox("Histogram Equalization")
        histogram_cb.setChecked(self.config_manager.filter_config.histogram_equalization)
        histogram_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'histogram_equalization', bool(state))
        )
        histogram_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(histogram_cb)
        
        motion_blur_cb = QCheckBox("Motion Blur")
        motion_blur_cb.setChecked(self.config_manager.filter_config.motion_blur)
        motion_blur_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'motion_blur', bool(state))
        )
        motion_blur_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(motion_blur_cb)
        
        # ========== НОВЫЕ ФИЛЬТРЫ ==========
        
        # Детектирование лиц
        face_cb = QCheckBox("Face Detection")
        face_cb.setChecked(self.config_manager.filter_config.face_detection)
        face_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'face_detection', bool(state))
        )
        face_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(face_cb)
        
        # Тепловая карта
        heatmap_cb = QCheckBox("Motion Heatmap")
        heatmap_cb.setChecked(self.config_manager.filter_config.heatmap)
        heatmap_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.filter_config, 'heatmap', bool(state))
        )
        heatmap_cb.stateChanged.connect(self.update_preview)
        scroll_layout.addWidget(heatmap_cb)
        
        scroll_layout.addStretch()
        scroll_content.setLayout(scroll_layout)
        scroll.setWidget(scroll_content)
        
        layout.addWidget(scroll)
        
        reset_button = QPushButton("Reset Filters")
        reset_button.clicked.connect(self.reset_filters)
        layout.addWidget(reset_button)
        
        widget.setLayout(layout)
        return widget
    
    def create_tracker_tab(self) -> QWidget:
        """Таб с трекером"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout()
        
        tracker_cb = QCheckBox("Enable Tracker")
        tracker_cb.setChecked(self.config_manager.tracker_config.enabled)
        tracker_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.tracker_config, 'enabled', bool(state))
        )
        scroll_layout.addWidget(tracker_cb)
        
        max_layout = QHBoxLayout()
        max_layout.addWidget(QLabel("Max objects:"))
        max_spin = QSpinBox()
        max_spin.setMinimum(1)
        max_spin.setMaximum(50)
        max_spin.setValue(self.config_manager.tracker_config.max_trackers)
        max_spin.valueChanged.connect(
            lambda v: setattr(self.config_manager.tracker_config, 'max_trackers', v)
        )
        max_layout.addWidget(max_spin)
        max_layout.addStretch()
        scroll_layout.addLayout(max_layout)
        
        redetect_layout = QHBoxLayout()
        redetect_layout.addWidget(QLabel("Redetection interval:"))
        redetect_spin = QSpinBox()
        redetect_spin.setMinimum(1)
        redetect_spin.setMaximum(300)
        redetect_spin.setValue(self.config_manager.tracker_config.redetection_interval)
        redetect_spin.valueChanged.connect(
            lambda v: setattr(self.config_manager.tracker_config, 'redetection_interval', v)
        )
        redetect_layout.addWidget(redetect_spin)
        redetect_layout.addStretch()
        scroll_layout.addLayout(redetect_layout)
        
        box_size_layout = QHBoxLayout()
        box_size_layout.addWidget(QLabel("Box size:"))
        box_size_spin = QSpinBox()
        box_size_spin.setMinimum(5)
        box_size_spin.setMaximum(100)
        box_size_spin.setValue(self.config_manager.tracker_config.box_size)
        box_size_spin.valueChanged.connect(
            lambda v: setattr(self.config_manager.tracker_config, 'box_size', v)
        )
        box_size_layout.addWidget(box_size_spin)
        box_size_layout.addStretch()
        scroll_layout.addLayout(box_size_layout)
        
        labels_cb = QCheckBox("Show labels")
        labels_cb.setChecked(self.config_manager.tracker_config.show_labels)
        labels_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.tracker_config, 'show_labels', bool(state))
        )
        scroll_layout.addWidget(labels_cb)
        
        connections_cb = QCheckBox("Show connections")
        connections_cb.setChecked(self.config_manager.tracker_config.show_connections)
        connections_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.tracker_config, 'show_connections', bool(state))
        )
        scroll_layout.addWidget(connections_cb)
        
        scroll_layout.addStretch()
        scroll_content.setLayout(scroll_layout)
        scroll.setWidget(scroll_content)
        
        layout.addWidget(scroll)
        widget.setLayout(layout)
        return widget
    
    def create_settings_tab(self) -> QWidget:
        """Таб с параметрами обработки и языком"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # ========== ЯЗЫКИ ==========
        lang_group = QGroupBox("Language / Язык")
        lang_layout = QHBoxLayout()
        
        self.lang_ru_radio = QRadioButton("Русский")
        self.lang_ru_radio.toggled.connect(lambda checked: self.on_language_changed('ru') if checked else None)
        lang_layout.addWidget(self.lang_ru_radio)
        
        self.lang_en_radio = QRadioButton("English")
        self.lang_en_radio.toggled.connect(lambda checked: self.on_language_changed('en') if checked else None)
        lang_layout.addWidget(self.lang_en_radio)
        
        # Установите текущий выбор
        if self.config_manager.ui_config.language == 'ru':
            self.lang_ru_radio.setChecked(True)
        else:
            self.lang_en_radio.setChecked(True)
        
        lang_group.setLayout(lang_layout)
        layout.addWidget(lang_group)
        
        # ========== ВОДЯНОЙ ЗНАК ==========
        watermark_cb = QCheckBox("Add watermark")
        watermark_cb.setChecked(self.config_manager.processing_config.add_watermark)
        watermark_cb.stateChanged.connect(
            lambda state: setattr(self.config_manager.processing_config, 'add_watermark', bool(state))
        )
        layout.addWidget(watermark_cb)
        
        layout.addWidget(QLabel("Watermark text:"))
        watermark_input = QLineEdit()
        watermark_input.setText(self.config_manager.processing_config.watermark_text)
        watermark_input.textChanged.connect(
            lambda text: setattr(self.config_manager.processing_config, 'watermark_text', text)
        )
        layout.addWidget(watermark_input)
        
        layout.addStretch()
        
        # ========== КНОПКИ ==========
        save_button = QPushButton("💾 Save Settings")
        save_button.clicked.connect(self.save_config)
        layout.addWidget(save_button)
        
        reset_button = QPushButton("↻ Reset to Default")
        reset_button.clicked.connect(self.reset_config)
        layout.addWidget(reset_button)
        
        widget.setLayout(layout)
        return widget
    
    # ========== ОБРАБОТЧИКИ ==========
    
    def load_video(self):
        """Загрузить видео"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            self, self.lang_manager('load_video'), "",
            "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)"
        )
        
        if file_path and self.processor.load_video(file_path):
            self.process_button.setEnabled(True)
            self.preview_slider.setMaximum(100)
            self.update_video_info()
            self.update_preview()
    
    def update_video_info(self):
        """Обновить информацию о видео"""
        if self.processor.video_info:
            info = self.processor.video_info
            text = f"{self.lang_manager('resolution')}: {info['width']}x{info['height']} | FPS: {info['fps']:.1f} | {self.lang_manager('duration')}: {format_time(info['duration'])} | {self.lang_manager('size')}: {info['file_size']:.2f}MB"
            self.video_info_label.setText(text)
    
    def update_preview(self):
        """Обновить preview"""
        if not self.processor.current_video_path:
            return
        
        position = self.preview_slider.value() / 100.0
        frame = self.processor.get_preview_frame(position)
        
        if frame is not None:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            
            max_w, max_h = 400, 300
            ratio = min(max_w / w, max_h / h)
            new_w, new_h = int(w * ratio), int(h * ratio)
            
            frame = cv2.resize(frame, (new_w, new_h))
            
            bytes_per_line = 3 * new_w
            q_img = QImage(frame.data, new_w, new_h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_img)
            self.preview_label.setPixmap(pixmap)
    
    def start_processing(self):
        """Начать обработку"""
        output_path, _ = QFileDialog.getSaveFileName(
            self, self.lang_manager('start_processing'), "",
            "MP4 Files (*.mp4);;AVI Files (*.avi)"
        )
        
        if not output_path:
            return
        
        self.process_button.setEnabled(False)
        self.load_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText(self.lang_manager('status_processing'))
        
        self.processing_thread = ProcessingThread(self.processor, output_path)
        self.processing_thread.progress.connect(self.update_progress)
        self.processing_thread.finished.connect(self.processing_finished)
        self.processing_thread.start()
    
    def cancel_processing(self):
        """Отменить обработку"""
        if self.processing_thread:
            self.processing_thread.terminate()
            self.processing_finished(False, "")
    
    def update_progress(self, value):
        """Обновить прогресс"""
        self.progress_bar.setValue(int(value))
    
    def processing_finished(self, success: bool, output_path: str):
        """Обработка завершена"""
        self.process_button.setEnabled(True)
        self.load_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        
        if success:
            self.status_label.setText(self.lang_manager('status_done'))
            self.progress_bar.setValue(100)
            QMessageBox.information(self, self.lang_manager('success'), f"{self.lang_manager('video_saved')}\n{output_path}")
        else:
            self.status_label.setText(self.lang_manager('status_error'))
            QMessageBox.warning(self, self.lang_manager('error'), self.lang_manager('failed_to_process'))
    
    def reset_filters(self):
        """Сбросить фильтры"""
        from config import FilterConfig
        self.config_manager.filter_config = FilterConfig()
        self.update_preview()
    
    def save_config(self):
        """Сохранить конфиг"""
        if self.config_manager.save_config():
            QMessageBox.information(self, self.lang_manager('success'), self.lang_manager('settings_saved'))
    
    def reset_config(self):
        """Сбросить конфиг"""
        self.config_manager.reset_to_defaults()
        QMessageBox.information(self, self.lang_manager('success'), "Settings reset!")
    
    def on_language_changed(self, lang):
        """Изменить язык"""
        self.config_manager.ui_config.language = lang
        self.lang_manager.set_language(lang)
        self.update_language_all()
    
    def update_language_all(self):
        """Обновить все тексты на экране"""
        self.setWindowTitle(self.lang_manager('title'))
        self.title_label.setText("🎬 " + self.lang_manager('app_name'))
        self.position_label.setText(self.lang_manager('position'))
        self.load_button.setText(self.lang_manager('load_video'))
        self.process_button.setText(self.lang_manager('start_processing'))
        self.cancel_button.setText(self.lang_manager('cancel'))
        self.status_label.setText(self.lang_manager('status_ready'))
        
        # Обновляем табы
        self.tabs.setTabText(0, self.lang_manager('filters'))
        self.tabs.setTabText(1, self.lang_manager('tracking'))
        self.tabs.setTabText(2, self.lang_manager('settings'))
    
    def apply_stylesheet(self):
        """Применить стиль"""
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; color: #ffffff; }
            QWidget { background-color: #1e1e1e; color: #ffffff; }
            QPushButton { background-color: #0d47a1; color: white; padding: 5px; border-radius: 3px; }
            QPushButton:hover { background-color: #1565c0; }
            QPushButton:pressed { background-color: #0d47a1; }
            QSlider::groove { background-color: #444; }
            QSlider::handle { background-color: #2196F3; }
            QCheckBox { color: #ffffff; }
            QRadioButton { color: #ffffff; }
            QLabel { color: #ffffff; }
            QTabWidget { background-color: #1e1e1e; }
            QTabBar::tab { background-color: #2c2c2c; color: #ffffff; padding: 5px; }
            QTabBar::tab:selected { background-color: #0d47a1; }
            QLineEdit { background-color: #2c2c2c; color: #ffffff; border: 1px solid #444; padding: 5px; }
            QSpinBox { background-color: #2c2c2c; color: #ffffff; border: 1px solid #444; }
            QComboBox { background-color: #2c2c2c; color: #ffffff; border: 1px solid #444; }
            QScrollArea { background-color: #1e1e1e; }
            QTextEdit { background-color: #2c2c2c; color: #ffffff; border: 1px solid #444; }
            QGroupBox { color: #ffffff; border: 1px solid #444; border-radius: 5px; margin-top: 10px; padding-top: 10px; }
        """)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = VideoProcessingApp()
    window.show()
    sys.exit(app.exec_())