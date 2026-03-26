import sys
from PyQt5.QtWidgets import QApplication
from gui import VideoProcessingApp

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = VideoProcessingApp()
    window.show()
    sys.exit(app.exec_())