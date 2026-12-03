import sys
from io import BytesIO
from pathlib import Path
from typing import Callable
from PIL import Image, ImageOps, UnidentifiedImageError, ImageFilter, ImageEnhance
from PyQt6.QtCore import Qt, QDir, QModelIndex, QItemSelection
from PyQt6.QtGui import QPixmap, QResizeEvent, QFileSystemModel, QShortcut, QKeySequence
from PyQt6.QtWidgets import QApplication, QMainWindow, QDialog, QFileDialog, QMessageBox, QTreeView, QVBoxLayout, QHBoxLayout, QLineEdit, QLabel, QPushButton, QAbstractItemView, QListWidget, QListWidgetItem, QFrame, QSlider
FilterFunc = Callable[[Image.Image], Image.Image]

class FolderPickerDialog(QDialog):
    IMAGE_FILTERS: list[str] = ['*.png', '*.jpg', '*.jpeg', '*.webp', '*.jfif']
    btn_up: QPushButton
    path_edit: QLineEdit
    tree: QTreeView
    label_info: QLabel
    btn_cancel: QPushButton
    btn_choose: QPushButton
    model: QFileSystemModel
    current_path: Path
    selected_folder: Path | None

    def __init__(self, parent=None, start_dir: Path | None=None) -> None:
        super().__init__(parent)
        self.setWindowTitle('Выбор папки')
        self.setMinimumSize(650, 430)
        self.resize(760, 500)
        self.current_path = start_dir or Path.home()
        self.selected_folder = None
        if not self.current_path.is_dir():
            self.current_path = Path.home()
        self.create_ui()
        self.create_model()
        self.set_style()
        self.navigate_to(self.current_path)

    def create_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(7)
        top_layout = QHBoxLayout()
        top_layout.setSpacing(6)
        self.btn_up = QPushButton('←')
        self.btn_up.setFixedSize(34, 30)
        self.btn_up.setToolTip('На уровень выше')
        self.path_edit = QLineEdit()
        self.path_edit.setFixedHeight(30)
        self.path_edit.setPlaceholderText('Путь к папке...')
        top_layout.addWidget(self.btn_up)
        top_layout.addWidget(self.path_edit)
        main_layout.addLayout(top_layout)
        self.tree = QTreeView()
        self.tree.setHeaderHidden(True)
        self.tree.setRootIsDecorated(False)
        self.tree.setItemsExpandable(False)
        self.tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tree.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        main_layout.addWidget(self.tree)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(6)
        self.label_info = QLabel('Выберите папку')
        self.label_info.setMinimumWidth(100)
        self.btn_cancel = QPushButton('Отмена')
        self.btn_cancel.setFixedHeight(32)
        self.btn_choose = QPushButton('Выбрать папку')
        self.btn_choose.setFixedHeight(32)
        self.btn_choose.setDefault(True)
        bottom_layout.addWidget(self.label_info)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.btn_cancel)
        bottom_layout.addWidget(self.btn_choose)
        main_layout.addLayout(bottom_layout)
        self.btn_up.clicked.connect(self.go_up)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_choose.clicked.connect(self.choose_folder)
        self.path_edit.returnPressed.connect(self.open_path)

    def create_model(self) -> None:
        self.model = QFileSystemModel(self)
        self.model.setFilter(QDir.Filter.AllDirs | QDir.Filter.Files | QDir.Filter.NoDotAndDotDot)
        self.model.setNameFilters(self.IMAGE_FILTERS)
        self.model.setNameFilterDisables(False)
        self.model.setReadOnly(True)
        self.tree.setModel(self.model)
        for column in range(1, 4):
            self.tree.hideColumn(column)
        self.tree.selectionModel().selectionChanged.connect(self.selection_changed)
        self.tree.doubleClicked.connect(self.open_index)

    def navigate_to(self, path: Path) -> None:
        if not path.is_dir():
            QMessageBox.warning(self, 'Ошибка', 'Папка не существует.')
            return
        self.current_path = path.resolve()
        index = self.model.setRootPath(str(self.current_path))
        self.tree.setRootIndex(index)
        self.tree.clearSelection()
        self.path_edit.setText(str(self.current_path))
        self.selected_folder = None
        self.label_info.setText('Выберите папку')
        self.btn_choose.setText('Выбрать папку')
        self.btn_up.setEnabled(self.current_path.parent != self.current_path)

    def go_up(self) -> None:
        parent = self.current_path.parent
        if parent != self.current_path:
            self.navigate_to(parent)

    def open_path(self) -> None:
        path = Path(self.path_edit.text()).expanduser()
        self.navigate_to(path)

    def selection_changed(self, selected: QItemSelection, deselected: QItemSelection) -> None:
        indexes = self.tree.selectionModel().selectedRows(0)
        if not indexes:
            self.selected_folder = None
            self.btn_choose.setText('Выбрать папку')
            return
        index: QModelIndex = indexes[0]
        if self.model.isDir(index):
            self.selected_folder = Path(self.model.filePath(index))
            self.btn_choose.setText('Выбрать выделенную')
            self.label_info.setText(self.selected_folder.name)
        else:
            self.selected_folder = None
            self.btn_choose.setText('Выбрать текущую')
            self.label_info.setText('Выбрана текущая папка')

    def open_index(self, index: QModelIndex) -> None:
        if self.model.isDir(index):
            path = Path(self.model.filePath(index))
            self.navigate_to(path)

    def choose_folder(self) -> None:
        folder = self.selected_folder or self.current_path
        if not folder.is_dir():
            return
        self.selected_folder = folder
        self.accept()

    def set_style(self) -> None:
        self.setStyleSheet('\n                    QDialog {\n                        background: #1e1e1e;\n                        color: #dddddd;\n                        font-family: "Segoe UI";\n                        font-size: 9pt;\n                    }\n\n                    QLabel {\n                        color: #aaaaaa;\n                        background: transparent;\n                    }\n\n                    QLineEdit {\n                        background: #292929;\n                        color: #eeeeee;\n                        border: 1px solid #383838;\n                        border-radius: 5px;\n                        padding: 5px 8px;\n                        selection-background-color: #49345f;\n                    }\n\n                    QLineEdit:focus {\n                        border: 1px solid #bb86fc;\n                    }\n\n                    QTreeView {\n                        background: #252525;\n                        color: #dddddd;\n                        border: 1px solid #353535;\n                        border-radius: 6px;\n                        outline: none;\n                        padding: 3px;\n                        selection-background-color: #49345f;\n                        selection-color: white;\n                    }\n\n                    QTreeView::item {\n                        padding: 3px 5px;\n                        border-radius: 3px;\n                    }\n\n                    QTreeView::item:hover {\n                        background: #353535;\n                    }\n\n                    QPushButton {\n                        background: #303030;\n                        color: #eeeeee;\n                        border: none;\n                        border-radius: 5px;\n                        padding: 5px 11px;\n                        min-width: 55px;\n                    }\n\n                    QPushButton:hover {\n                        background: #414141;\n                    }\n\n                    QPushButton:pressed {\n                        background: #49345f;\n                    }\n\n                    QPushButton:disabled {\n                        background: #252525;\n                        color: #666666;\n                    }\n\n                    QScrollBar:vertical {\n                        background: #1e1e1e;\n                        width: 8px;\n                        margin: 3px 1px;\n                        border: none;\n                    }\n\n                    QScrollBar::handle:vertical {\n                        background: #484848;\n                        border-radius: 4px;\n                        min-height: 24px;\n                    }\n\n                    QScrollBar::handle:vertical:hover {\n                        background: #bb86fc;\n                    }\n\n                    QScrollBar::add-line:vertical,\n                    QScrollBar::sub-line:vertical {\n                        height: 0px;\n                        border: none;\n                    }\n\n                    QScrollBar::add-page:vertical,\n                    QScrollBar::sub-page:vertical {\n                        background: transparent;\n                    }\n\n                    QScrollBar:horizontal {\n                        background: #1e1e1e;\n                        height: 8px;\n                        margin: 1px 3px;\n                        border: none;\n                    }\n\n                    QScrollBar::handle:horizontal {\n                        background: #484848;\n                        border-radius: 4px;\n                        min-width: 24px;\n                    }\n\n                    QScrollBar::handle:horizontal:hover {\n                        background: #bb86fc;\n                    }\n\n                    QScrollBar::add-line:horizontal,\n                    QScrollBar::sub-line:horizontal {\n                        width: 0px;\n                        border: none;\n                    }\n\n                    QScrollBar::add-page:horizontal,\n                    QScrollBar::sub-page:horizontal {\n                        background: transparent;\n                    }\n                ')

class PhotoApp(QMainWindow):
    # Поддерживаемые форматы изображений
    IMAGE_EXTENSIONS: set[str] = {'.png', '.jpg', '.jpeg', '.webp', '.jfif'}

    # Основные панели интерфейса
    filePanel: QFrame
    sidePanel: QFrame
    btnToggleFiles: QPushButton
    btnToggleSettings: QPushButton

    # Кнопки управления изображением
    btnRotateLeft: QPushButton
    btnRotateRight: QPushButton
    btnMirrorH: QPushButton
    btnMirrorV: QPushButton
    btnUndo: QPushButton
    btnApplyFilters: QPushButton
    btnOpen: QPushButton
    btnSave: QPushButton
    btnDelete: QPushButton

    # Список файлов и отображение изображения
    fileList: QListWidget
    imagePreview: QLabel
    labelFileInfo: QLabel
    labelFilterPreview: QLabel

    # Элементы управления фильтрами
    checkBW: QPushButton
    sliderBrightness: QSlider
    sliderContrast: QSlider
    sliderSharpness: QSlider
    sliderBlur: QSlider
    sliderSize: QSlider

    # Подписи значений слайдеров
    labelValueBrightness: QLabel
    labelValueContrast: QLabel
    labelValueSharpness: QLabel
    labelValueBlur: QLabel
    labelValueSize: QLabel

    # Горячие клавиши
    undo_shortcut: QShortcut

    # Данные открытой папки
    folder_path: Path | None
    images: list[Path]
    current_image_path: Path | None

    # Состояние изображения
    orig_image: Image.Image | None
    cur_image: Image.Image | None
    preview_image: Image.Image | None

    # Цепочка применённых фильтров
    filters: list[FilterFunc]


    def __init__(self) -> None:
        super().__init__()
        from PyQt6 import uic
        uic.loadUi('UIPhoto.ui', self)
        self.folder_path = None
        self.images = []
        self.filters = []
        self.orig_image = None
        self.cur_image = None
        self.preview_image = None
        self.current_image_path = None
        self.init_ui()

    def init_ui(self) -> None:
        self.btnToggleFiles.clicked.connect(self.close_file)
        self.btnToggleSettings.clicked.connect(self.close_filter)
        self.btnRotateLeft.clicked.connect(self.rotate_left)
        self.btnRotateRight.clicked.connect(self.rotate_right)
        self.btnMirrorH.clicked.connect(self.mirror_horizontall)
        self.btnMirrorV.clicked.connect(self.mirror_verticall)
        self.btnDelete.clicked.connect(self.delete_file_button)
        self.btnOpen.clicked.connect(self.open_direct)
        self.btnSave.clicked.connect(self.save_file_button)
        self.btnUndo.clicked.connect(self.undo_last_filter)
        self.btnApplyFilters.clicked.connect(self.apply_pending_filters)
        self.fileList.itemClicked.connect(self.set_image)
        self.imagePreview.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.checkBW.setCheckable(True)
        self.checkBW.toggled.connect(self.update_filter_preview)

        slider_labels = ((self.sliderBrightness, self.labelValueBrightness),
                         (self.sliderContrast, self.labelValueContrast),
                         (self.sliderSharpness, self.labelValueSharpness),
                         (self.sliderBlur, self.labelValueBlur))

        for slider, label in slider_labels:
            slider.valueChanged.connect(lambda value, target=label: target.setText(str(value)))
            slider.valueChanged.connect(self.update_filter_preview)

        self.sliderSize.valueChanged.connect(lambda value: self.labelValueSize.setText(f'{value}%'))
        self.sliderSize.valueChanged.connect(self.update_filter_preview)

        self.undo_shortcut = QShortcut(QKeySequence.StandardKey.Undo, self)
        self.undo_shortcut.activated.connect(self.undo_last_filter)
        self.update_action_buttons()

    def add_filter(self, filter_func: FilterFunc) -> None:
        """Добавить мгновенное действие (поворот/отражение) в цепочку."""
        if self.orig_image is None:
            return
        self.filters.append(filter_func)
        self.apply_filters()

    def create_adjustment_filters(self) -> list[FilterFunc]:
        """Собрать отдельные фильтры из текущих настроек правой панели."""
        filters: list[FilterFunc] = []
        brightness = self.sliderBrightness.value()
        contrast = self.sliderContrast.value()
        sharpness = self.sliderSharpness.value()
        blur = self.sliderBlur.value()
        resize_percent = self.sliderSize.value()

        if brightness:
            factor = 1 + brightness / 100
            filters.append(lambda image, value=factor: ImageEnhance.Brightness(image).enhance(value))

        if contrast:
            factor = 1 + contrast / 100
            filters.append(lambda image, value=factor: ImageEnhance.Contrast(image).enhance(value))

        if sharpness:
            factor = 1 + sharpness / 100
            filters.append(lambda image, value=factor: ImageEnhance.Sharpness(image).enhance(value))

        if blur:
            factor = blur
            filters.append(lambda image, value=factor: image.filter(ImageFilter.GaussianBlur(radius=value)))
        if self.checkBW.isChecked():
            filters.append(lambda image:image.convert('L'))

        if resize_percent != 100:

            def res_img(img,percent= resize_percent):
                w,h = img.size
                new_size = (max(1, round(w * percent / 100)), max(1, round(h * percent / 100)))
                return img.resize(new_size, resample=Image.Resampling.LANCZOS)

            filters.append(res_img)


        return filters

    def has_pending_filters(self) -> bool:
        return bool(self.create_adjustment_filters())

    def update_action_buttons(self) -> None:
        has_image = self.orig_image is not None
        self.btnUndo.setEnabled(bool(self.filters))
        self.btnApplyFilters.setEnabled(has_image and self.has_pending_filters())

    def update_filter_preview(self, *_args) -> None:
        """Показать черновые настройки поверх уже применённых фильтров."""
        if self.cur_image is None:
            self.preview_image = None
            self.labelFilterPreview.setText('Откройте изображение')
            self.update_action_buttons()
            return
        preview = self.cur_image.copy()
        pending_filters = self.create_adjustment_filters()

        try:
            for filter_func in pending_filters:
                preview = filter_func(preview)
        except Exception as error:
            QMessageBox.warning(self, 'Ошибка предпросмотра', str(error))
            self.update_action_buttons()
            return
        self.preview_image = preview
        self.show_image(self.preview_image)
        self.labelFilterPreview.setText('Предпросмотр · не применено' if pending_filters else 'Нет новых изменений')
        self.update_action_buttons()

    def apply_pending_filters(self) -> None:
        """Сохранить текущие настройки панели в filters одним шагом."""
        if self.orig_image is None:
            return
        pending_filters = self.create_adjustment_filters()
        if not pending_filters:
            return
        self.filters.extend(pending_filters)
        self.reset_adjustment_controls()
        self.apply_filters()

    def reset_adjustment_controls(self) -> None:
        """Вернуть настройки коррекции к нейтральным значениям."""
        from PyQt6.QtCore import QSignalBlocker
        controls = (self.sliderBrightness, self.sliderContrast, self.sliderSharpness, self.sliderBlur, self.sliderSize, self.checkBW)
        blockers = []
        for control in controls:
            blockers.append(QSignalBlocker(control))
        self.sliderBrightness.setValue(0)
        self.sliderContrast.setValue(0)
        self.sliderSharpness.setValue(0)
        self.sliderBlur.setValue(0)
        self.sliderSize.setValue(100)
        self.checkBW.setChecked(False)
        self.labelValueBrightness.setText('0')
        self.labelValueContrast.setText('0')
        self.labelValueSharpness.setText('0')
        self.labelValueBlur.setText('0')
        self.labelValueSize.setText('100%')
        del blockers

    def apply_filters(self) -> None:
        """Рассчитать применённую цепочку, затем показать черновой предпросмотр."""
        if self.orig_image is None:
            return
        result = self.orig_image.copy()
        try:
            for filter_func in self.filters:
                result = filter_func(result)
        except Exception as error:
            QMessageBox.warning(self, 'Ошибка фильтра', str(error))
            return
        self.cur_image = result
        self.update_filter_preview()

    def undo_last_filter(self) -> None:
        """Убрать последний фильтр из применённой цепочки."""
        if not self.filters:
            return
        self.filters.pop()
        self.apply_filters()

    def reset_filters(self) -> None:
        """Сбросить применённые и ожидающие применения фильтры."""
        self.filters.clear()
        self.reset_adjustment_controls()
        if self.orig_image is not None:
            self.cur_image = self.orig_image.copy()
            self.update_filter_preview()
        else:
            self.preview_image = None
        self.update_action_buttons()

    def open_direct(self) -> None:
        start_dir = self.folder_path or Path.home()
        dialog = FolderPickerDialog(self, start_dir)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        folder_path = dialog.selected_folder
        if folder_path is None:
            return
        try:
            self.images = []
            for path in folder_path.iterdir():
                if path.is_file() and path.suffix.lower() in self.IMAGE_EXTENSIONS:
                    self.images.append(path)
            self.images.sort(key=lambda path: path.name.casefold())
        except OSError as error:
            QMessageBox.warning(self, 'Ошибка', f'Не удалось прочитать папку:\n{error}')
            return
        self.folder_path = folder_path
        self.fileList.clear()
        names: list[str] = []
        for path in self.images:
            names.append(path.name)
        self.fileList.addItems(names)
        self.clear_image()
        if self.images:
            self.fileList.setCurrentRow(0)
            self.set_image(self.fileList.item(0))
        else:
            self.labelFileInfo.setText('В папке нет изображений')

    def close_file(self) -> None:
        self.filePanel.setVisible(not self.filePanel.isVisible())

    def close_filter(self) -> None:
        self.sidePanel.setVisible(not self.sidePanel.isVisible())

    def set_image(self, item: QListWidgetItem | None=None) -> None:
        if item is None:
            item = self.fileList.currentItem()
        if item is None or self.folder_path is None:
            return
        image_path = self.folder_path / item.text()
        try:
            with Image.open(image_path) as image:
                image = ImageOps.exif_transpose(image)
                if image.mode not in ('RGB', 'RGBA', 'L'):
                    has_alpha = 'A' in image.getbands() or 'transparency' in image.info
                    image = image.convert('RGBA' if has_alpha else 'RGB')
                self.orig_image = image.copy()
            self.filters.clear()
            self.reset_adjustment_controls()
            self.cur_image = self.orig_image.copy()
            self.preview_image = self.cur_image.copy()
            self.current_image_path = image_path
            self.update_filter_preview()
            self.set_info()
        except (OSError, UnidentifiedImageError) as error:
            QMessageBox.warning(self, 'Ошибка', f'Не удалось открыть изображение:\n{error}')

    def show_image(self, image: Image.Image | None) -> None:
        if image is None:
            return
        try:
            buffer = BytesIO()
            image.save(buffer, format='PNG')
            pixmap = QPixmap()
            if not pixmap.loadFromData(buffer.getvalue()):
                return
            if pixmap.width() > self.imagePreview.width() or pixmap.height() > self.imagePreview.height():
                pixmap = pixmap.scaled(self.imagePreview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.imagePreview.setPixmap(pixmap)
        except (OSError, ValueError) as error:
            print(f'Ошибка отображения: {error}')

    def clear_image(self) -> None:
        self.orig_image = None
        self.cur_image = None
        self.preview_image = None
        self.current_image_path = None
        self.filters.clear()
        self.reset_adjustment_controls()
        self.imagePreview.clear()
        self.labelFileInfo.clear()
        self.labelFilterPreview.setText('Откройте изображение')
        self.update_action_buttons()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if self.preview_image is not None:
            self.show_image(self.preview_image)

    def rotate_left(self) -> None:
        self.add_filter(lambda img: img.rotate(90, expand=True))

    def rotate_right(self) -> None:
        self.add_filter(lambda img: img.rotate(-90, expand=True))

    def mirror_horizontall(self) -> None:
        self.add_filter(lambda img: img.transpose(Image.Transpose.FLIP_LEFT_RIGHT))

    def mirror_verticall(self) -> None:
        self.add_filter(lambda img: img.transpose(Image.Transpose.FLIP_TOP_BOTTOM))


    def delete_file_button(self) -> None:
        if self.current_image_path is None:
            return
        result = QMessageBox.question(self, 'Удаление', f'Удалить {self.current_image_path.name}?', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if result != QMessageBox.StandardButton.Yes:
            return
        try:
            deleted_path = self.current_image_path
            deleted_path.unlink()
            self.images.remove(deleted_path)
            row = self.fileList.currentRow()
            self.fileList.takeItem(row)
            self.clear_image()
            if self.fileList.count() > 0:
                new_row = min(row, self.fileList.count() - 1)
                self.fileList.setCurrentRow(new_row)
                self.set_image(self.fileList.currentItem())
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, 'Ошибка', f'Не удалось удалить файл:\n{error}')


    def save_file_button(self) -> None:
        if self.cur_image is None:
            return
        if self.current_image_path is not None:
            default_path = self.current_image_path.with_name(self.current_image_path.stem + '_edited.png')
        else:
            default_path = Path.home() / 'image_edited.png'
        file_path, selected_filter = QFileDialog.getSaveFileName(self, 'Сохранить изображение', str(default_path), 'PNG (*.png);;JPEG (*.jpg *.jpeg);;WEBP (*.webp)')
        if not file_path:
            return
        destination = Path(file_path)
        if not destination.suffix:
            if selected_filter.startswith('JPEG'):
                destination = destination.with_suffix('.jpg')
            elif selected_filter.startswith('WEBP'):
                destination = destination.with_suffix('.webp')
            else:
                destination = destination.with_suffix('.png')
        formats: dict[str, str] = {'.png': 'PNG', '.jpg': 'JPEG', '.jpeg': 'JPEG', '.webp': 'WEBP'}
        image_format = formats.get(destination.suffix.lower())
        if image_format is None:
            QMessageBox.warning(self, 'Ошибка', 'Неподдерживаемый формат.')
            return
        try:
            image = self.cur_image
            if image_format == 'JPEG':
                rgba = image.convert('RGBA')
                background = Image.new('RGB', rgba.size, 'white')
                background.paste(rgba, mask=rgba.getchannel('A'))
                image = background
                image.save(destination, format='JPEG', quality=95)
            else:
                image.save(destination, format=image_format)
            QMessageBox.information(self, 'Сохранение', f'Изображение сохранено:\n{destination}')
        except OSError as error:
            QMessageBox.warning(self, 'Ошибка', f'Не удалось сохранить изображение:\n{error}')

    def set_info(self) -> None:
        if self.orig_image is None or self.current_image_path is None:
            return
        width, height = self.orig_image.size
        try:
            file_size = self.current_image_path.stat().st_size / 1024
            size_text = f'{file_size:.1f} KB'
        except OSError:
            size_text = 'Неизвестен'
        text = f'Размер: {width} × {height} px    |    Формат: {self.current_image_path.suffix.upper()}    |    Цвет: {self.orig_image.mode}    |    Размер файла: {size_text}'
        self.labelFileInfo.setText(text)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = PhotoApp()
    window.showMaximized()
    sys.exit(app.exec())
