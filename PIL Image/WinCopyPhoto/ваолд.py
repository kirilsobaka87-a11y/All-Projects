import sys
from pathlib import Path

from PIL import Image
from PIL.ImageQt import ImageQt
from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QMainWindow, QApplication, QPushButton, QFrame,
    QListWidget, QLabel, QFileDialog,
)


class PhotoApp(QMainWindow):
    btnToggleFiles: QPushButton
    btnToggleSettings: QPushButton
    filePanel: QFrame
    sidePanel: QFrame
    btnRotateLeft: QPushButton
    btnRotateRight: QPushButton
    btnMirrorH: QPushButton
    btnMirrorV: QPushButton
    btnDelete: QPushButton
    btnOpen: QPushButton
    btnSave: QPushButton
    fileList: QListWidget
    labelFileInfo: QLabel
    imagePreview: QLabel

    def __init__(self):
        super().__init__()
        uic.loadUi('UIPhoto.ui', self)
        self.init_ui()
        self.orig_image = None
        self.images = []        # список Path
        self.current_dir = None

    def init_ui(self):
        self.btnToggleFiles.clicked.connect(self.close_file)
        self.btnToggleSettings.clicked.connect(self.close_filter)
        self.btnRotateLeft.clicked.connect(self.rotate_left)
        self.btnRotateRight.clicked.connect(self.rotate_right)
        self.btnMirrorH.clicked.connect(self.mirror_horizontall)
        self.btnMirrorV.clicked.connect(self.mirror_verticall)
        self.btnDelete.clicked.connect(self.delete_file_button)
        self.btnOpen.clicked.connect(self.open_direct)
        self.btnSave.clicked.connect(self.save_file_button)
        self.fileList.itemClicked.connect(self.set_image)

    def open_direct(self):
        path = QFileDialog.getExistingDirectory(
            self, 'open directory', '',
            options=QFileDialog.Option.DontUseNativeDialog,
        )
        if not path:
            return
        folder_path = Path(path)
        extensions = {'.png', '.jpg', '.jpeg', '.webp', '.jfif'}
        files = sorted(
            f for f in folder_path.iterdir()
            if f.is_file() and f.suffix.lower() in extensions
        )

        self.current_dir = folder_path
        self.images = files           # сбрасываем, чтобы не копились дубликаты
        self.fileList.clear()
        self.fileList.addItems([p.name for p in files])

    def close_file(self):
        self.filePanel.setVisible(not self.filePanel.isVisible())

    def close_filter(self):
        self.sidePanel.setVisible(not self.sidePanel.isVisible())

    def rotate_left(self):
        pass

    def rotate_right(self):
        pass

    def mirror_horizontall(self):
        pass

    def mirror_verticall(self):
        pass

    def delete_file_button(self):
        pass

    def open_file_button(self):
        pass

    def save_file_button(self):
        pass

    def set_image(self, item):
        if item is None:
            item = self.fileList.currentItem()
        if item is None:
            return
        name = item.text()
        full_path = self.current_dir / name if self.current_dir else Path(name)
        self.orig_image = Image.open(full_path)
        self.show_image(self.orig_image)
        self.set_info()

    def show_image(self, pil_image):
        # Конвертируем PIL -> QPixmap и масштабируем под QLabel
        pixmap = QPixmap.fromImage(ImageQt(pil_image))
        scaled = pixmap.scaled(
            self.imagePreview.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.imagePreview.setPixmap(scaled)

    def set_info(self):
        if not self.orig_image:
            return
        text = f"Размер: {self.orig_image.size}, режим: {self.orig_image.mode}"
        self.labelFileInfo.setText(text)


app = QApplication(sys.argv)
ex = PhotoApp()
ex.show()
ex.showMaximized()
sys.exit(app.exec())