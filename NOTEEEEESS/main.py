import json
import sys
import re
from PyQt5 import uic, QtCore
from PyQt5.QtWidgets import QApplication, QListWidget, QWidget, QMainWindow, QPushButton, QTextEdit, QLineEdit, \
    QMessageBox, QInputDialog, QLabel

'''Заметки в json'''

class NotesApp(QMainWindow):
    deleteNoteButton:QPushButton
    addNoteButton:QPushButton
    save_btn:QPushButton
    tagButton:QPushButton
    delTagsButton:QPushButton
    searchTagsButton:QPushButton
    notesTextEdit:QTextEdit
    notesNameLineEdit:QLineEdit
    searchLineEdit:QLineEdit
    notesListWidget:QListWidget
    tagsListWidget:QListWidget
    lineEdit:QLineEdit


    def __init__(self):
        super().__init__()
        uic.loadUi('smart_notes.ui',self)
        self.notes = {}
        self.file_name = 'scifi_notes_3000.json'
        self.init_connect()
        self.open_()
        self.update_notes()
        self.current_note = None

    def init_connect(self):
        self.notesListWidget.itemClicked.connect(self.show_note_details)
        self.deleteNoteButton.clicked.connect(self.del_notes)
        self.save_btn.clicked.connect(self.save_notes)
        self.addNoteButton.clicked.connect(self.new_note)
        self.searchLineEdit.textChanged.connect(self.search_note)
        self.tagButton.clicked.connect(self.addTagButton)
        self.delTagsButton.clicked.connect(self.del_tags)
        self.lineEdit.textChanged.connect(self.search_line_tag)

    def save(self):
        with open(self.file_name,'w',encoding='utf-8')as file:
            # Сортируем по значению (item[1])
            sorted_by_key = dict(sorted(self.notes.items(),
            key=lambda item: self.get_number_from_key(item[0])))
            json.dump(sorted_by_key,file,indent=4,ensure_ascii=False)

    def open_(self):
        with open(self.file_name, "r",encoding='utf-8') as file:
            data = json.load(file)
        self.notes = dict(sorted(data.items(),
        key=lambda item: self.get_number_from_key(item[0])))

    @staticmethod
    def get_number_from_key(key_string):
        # Теперь функция принимает ЧИСТУЮ СТРОКУ ключа, это безопаснее
        match = re.search(r'#(\d+)', str(key_string))
        if match:
            return int(match.group(1))
        return 0  # Если хештег не найден

    def update_tags(self,key, filter_list=None):
        self.tagsListWidget.clear()
        items = filter_list if filter_list is not None else self.notes[key]['теги']
        self.tagsListWidget.addItems(items)

    def update_notes(self, filter_list=None):
        self.notesListWidget.clear()
        items = filter_list if filter_list is not None else self.notes.keys()
        self.notesListWidget.addItems(items)

    def show_note_details(self,item):
        note_name = item.text()
        self.current_note = note_name
        self.notesNameLineEdit.setText(note_name)
        text = self.notes[note_name]['текст']
        tags = self.notes[note_name]['теги']
        self.tagsListWidget.clear()
        self.tagsListWidget.addItems(tags)
        self.notesTextEdit.setText(text)

    def save_notes(self):
        item = self.notesListWidget.currentItem()
        if not item:
            return
        new_title = self.notesNameLineEdit.text()
        old_title = item.text()
        new_text = self.notesTextEdit.toPlainText()
        new_tags = list()
        for i in range(self.tagsListWidget.count()):
            new_tags.append(self.tagsListWidget.item(i).text())
        if old_title != new_title:
            del self.notes[old_title]
        self.notes[new_title] = {'текст':new_text,'теги':new_tags}
        self.update_notes()
        self.save()
        fitem = self.notesListWidget.findItems(new_title,QtCore.Qt.MatchExactly)
        if fitem:
            self.notesListWidget.setCurrentItem(fitem[0])
        self.current_note = new_title

    def search_note(self):
        search_text = self.searchLineEdit.text().lower()
        filtered = [title for title in self.notes.keys() if search_text in title.lower()]
        self.update_notes(filtered)

    def search_line_tag(self):
        # Превращаем в set для моментального поиска и автоматического удаления дубликатов
        found_keys = set()
        text_for_search = self.lineEdit.text().lower()
        # Если строка поиска пустая, можно сразу обновить интерфейс всеми заметками
        if not text_for_search:
            self.update_notes(list(self.notes.keys()))
            return
        for key, note_data in self.notes.items():
            # Быстрый проход по тегам заметки
            for tag in note_data.get('теги', []):
                if tag.lower().startswith(text_for_search):
                    found_keys.add(key)
                    break  # Заметка уже подошла, остальные её теги проверять не нужно!
        # Переводим обратно в список для вашего метода обновления
        self.update_notes(list(found_keys))

    def new_note(self):
        new_title = 'Новая заметка'
        new_text = 'Здесь текст писать!'
        new_tags = list()
        self.notes[new_title] = {'текст':new_text,'теги':new_tags}
        self.update_notes()
        self.tagsListWidget.clear()
        self.notesTextEdit.setText(new_text)
        self.notesNameLineEdit.setText(new_title)
        fitem = self.notesListWidget.findItems(new_title,QtCore.Qt.MatchExactly)
        if fitem:
            self.notesListWidget.setCurrentItem(fitem[0])
        self.current_note = new_title
        self.save()

    def addTagButton(self):
        item = self.notesListWidget.currentItem()
        if not item:
            return
        text, ok = QInputDialog.getText(self, 'Ввод данных', 'Введите название тега:')
        if ok and text:
            text_item = item.text()
            current_tags = self.notes[text_item]['теги']
            current_tags.append(text)
            print(current_tags)
            self.notes[text_item]['теги'] = current_tags
            self.save()
            self.update_notes()
            fitem = self.notesListWidget.findItems(text_item,QtCore.Qt.MatchFlag.MatchExactly)
            if fitem:
                self.notesListWidget.setCurrentItem(fitem[0])
            self.update_tags(text_item)

    def del_tags(self):
        item = self.tagsListWidget.currentItem()
        if not item:
            return
        tag_name = item.text()
        tags = self.notes[self.current_note]['теги']
        tags.remove(tag_name)
        self.notes[self.current_note]['теги'] = tags
        self.save()
        self.update_tags(self.current_note)

    def del_notes(self):
        item = self.notesListWidget.currentItem()
        if not item:
            return
        note_name = item.text()
        if note_name in self.notes:
            del self.notes[note_name]
            self.update_notes()
            self.tagsListWidget.clear()
            self.notesTextEdit.clear()
            self.notesNameLineEdit.clear()
            self.save()

app = QApplication(sys.argv)
ex = NotesApp()
ex.show()
sys.exit(app.exec_())



