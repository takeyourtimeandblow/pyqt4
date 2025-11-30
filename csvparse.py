import sys
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableView,
                            QApplication, QTableWidgetItem, QHeaderView,
                            QLineEdit)
from PyQt5.QtGui import QStandardItemModel, QStandardItem
from PyQt5.QtCore import QSortFilterProxyModel, QRegularExpression, Qt
from PyQt5 import uic

import pandas as pd

def read_data(fname):
    return pd.read_csv(fname).to_dict()
                  
 
#Main Window
class App(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi("table.ui", self)
 
        self.createTable()
        
        self.lineEdit.textChanged.connect(self.changeFilter)
        self.lineEdit_2.textChanged.connect(self.changeFilter)

        self.setLayout(self.verticalLayout)
 
        #Show window
        self.show()
 
    #Create table
    def createTable(self):
        self.data = read_data('./rez.csv')
        del self.data['Unnamed: 8']
        
        rows = len(max(self.data.values(), key=len))
        cols = len(self.data)

        model = QStandardItemModel(cols, rows)

        #Row count
        model.setRowCount(rows)

        #Column count
        model.setColumnCount(cols)
        model.setHorizontalHeaderLabels(self.data.keys())
        
        for x, (name, col) in enumerate(self.data.items()):
            for y, row in enumerate(col.values()):
                model.setItem(y,x, QStandardItem(str(row)))

        self.proxy_model = QSortFilterProxyModel()
        self.proxy_model.setSourceModel(model)
        self.proxy_model.setFilterKeyColumn(2)
        self.table_view.setModel(self.proxy_model)

        self.table_view.horizontalHeader().setStretchLastSection(True)
        self.table_view.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch)


    def changeFilter(self, i):
        school_text = self.lineEdit.text().strip()
        class_text = self.lineEdit_2.text().strip()
        
        # Проверяем корректность ввода
        
        # Собираем regex для фильтрации
        regex_parts = ['sh-kaluga16-']
        
        # Часть для школы
        if school_text:
            # Добавляем ведущие нули если нужно
            school_num = school_text.zfill(2)
            regex_parts.append(school_num)
        else:
            regex_parts.append(r'\d{2}')
            
        regex_parts.append('-')
        
        # Часть для класса
        if class_text:
            # Добавляем ведущие нули если нужно
            class_num = class_text.zfill(2)
            regex_parts.append(class_num)
        else:
            regex_parts.append(r'\d{2}')
            
        regex_parts.append(r'-\d+')
        
        regex_pattern = ''.join(regex_parts)
        
        # Применяем фильтр
        self.proxy_model.setFilterRegExp(regex_pattern)
 
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = App()
    sys.exit(app.exec_())
