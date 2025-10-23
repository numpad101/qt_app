import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QListView
from PySide6.QtCore import QStringListModel
from src.widgets.main_window import Ui_MainWindow
from src.parser import Parser


class MyMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setWindowTitle("Расписание ИУАИТ by numpad101 v1.0")
        # Подключить сигнал на клик по элементу
        self.ui.listView.clicked.connect(self.on_item_clicked)

        self.course_number = None  # хранит выбранный номер курса
        # Получите список групп и их ID
        self.parser = Parser()
        self.groups, self.g_ids = self.parser.get_groups(course=self.course_number)  # получаем оба списка
        # Создайте модель и установить ее
        self.model = QStringListModel(self.groups)
        self.ui.listView.setModel(self.model)

        # Подключение сигналов
        self.ui.radioButton_1.toggled.connect(self.update_course_number)
        self.ui.radioButton_2.toggled.connect(self.update_course_number)
        self.ui.radioButton_3.toggled.connect(self.update_course_number)
        self.ui.radioButton_4.toggled.connect(self.update_course_number)

    def on_item_clicked(self, index):
        date = self.get_selected_date()

        row = index.row()
        self.parser.get_schedule(row, self.course_number, date, self)

    def get_selected_date(self):
        date = self.ui.calendarWidget.selectedDate()
        num_day_of_week = date.dayOfWeek() - 1


        return [date.toString('yyyy-MM-dd'), num_day_of_week]

    def update_course_number(self):
        if self.ui.radioButton_1.isChecked():
            self.course_number = 1
        elif self.ui.radioButton_2.isChecked():
            self.course_number = 2
        elif self.ui.radioButton_3.isChecked():
            self.course_number = 3
        elif self.ui.radioButton_4.isChecked():
            self.course_number = 4
        else: self.course_number = None

        if self.course_number:
            self.groups, self.g_ids = self.parser.get_groups(course=self.course_number)
            self.model.setStringList(self.groups)

        print(f"Обновленный курс: {self.course_number}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyMainWindow()
    window.show()
    sys.exit(app.exec())