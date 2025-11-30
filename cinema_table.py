import sys
from PyQt5 import QtCore, QtMultimedia
from PyQt5.QtWidgets import QApplication, QWidget, QMainWindow, QHeaderView, QDialog, QMessageBox
from PyQt5.QtGui import QStandardItemModel, QStandardItem
from PyQt5.QtCore import QSortFilterProxyModel, QRegularExpression, Qt
from PyQt5 import uic

import sqlite3
con = sqlite3.connect("films_db.sqlite")
# Создание курсора
cur = con.cursor()
# Выполнение запроса и получение всех результатов
result = cur.execute(
"""SELECT f.TITLE, f.YEAR, g.TITLE, f.DURATION
FROM FILMS f, GENRES g
WHERE f.GENRE = g.ID"""
).fetchall() #0: фильм, #1: Год, #2: Жанр, #3; Длит-сть,

res_genres = tuple(x[0] for x in cur.execute(
"""SELECT TITLE
FROM GENRES
"""
).fetchall()
)
print(res_genres)

#print(*result, sep='\n')

class AddRowDialog(QDialog):
    def __init__(self):
        super().__init__()
        uic.loadUi('cinema_dialog.ui', self)
        #self.info = None        

    def get(self):
        if not self.le1.text().isdigit() or int(self.le1.text()) < 0:
            raise ValueError(f'Неправильная дата фильма ({self.le1.text()})')
        if not self.le3.text().isdigit() or int(self.le3.text()) < 0:
            raise ValueError(f'Некорректная время фильма ({self.le3.text()})')
        if self.le2.text() not in res_genres:
            raise ValueError(f'Такого Жанра фильма нет в базе данных ({self.le3.text()})')             
        return (self.le.text(), self.le1.text(), self.le2.text(), self.le3.text())

class CinemaTable(QMainWindow):
    def __init__(self):
        super().__init__()	 
        uic.loadUi('cinema_table.ui', self)
        self.dialog = None
        self.centralwidget.setLayout(self.mainL)
        self.actionAdd.triggered.connect(self.addRow)
        self.actionQuit.triggered.connect(sys.exit)
        
        self.createTable()

    def createTable(self):
        rows = 1
        cols = len(result[0])

        self.model = QStandardItemModel(cols, rows)

        #Row count
        self.model.setRowCount(rows)

        #Column count
        self.model.setColumnCount(cols)
        self.model.setHorizontalHeaderLabels(['Фильм', 'Год', 'Жанр', 'Длит-сть'])
        
        for y, row in enumerate(result):
            for x, col in enumerate(row):
                self.model.setItem(y, x, QStandardItem(str(col)))

        self.proxy_model = QSortFilterProxyModel()
        self.proxy_model.setSourceModel(self.model)
        #self.proxy_model.setFilterKeyColumn(2)
        self.tableView.setModel(self.proxy_model)

        self.tableView.horizontalHeader().setStretchLastSection(True)
        self.tableView.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch)

        self.lastId = self.model.rowCount()

    def addRow(self):
        try:
            self.dialog = AddRowDialog()
            if self.dialog.exec() == QDialog.Accepted:
                for x, el in enumerate(self.dialog.get()): 
                    self.model.setItem(self.lastId, x, QStandardItem(str(el)))
                self.lastId = self.model.rowCount()
        except Exception as e:
            qw = QWidget()
            QMessageBox.warning(qw, "Warning", f'Введены некорректные данные: {e}')
            qw.show()
            
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CinemaTable()
    ex.show()
    con.close()
    sys.exit(app.exec())
