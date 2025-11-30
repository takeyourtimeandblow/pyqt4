import sys
import random

from PyQt5.QtWidgets import QApplication, QWidget, QPushButton
from PyQt5.QtCore import Qt, QPoint

class RunawayButtonWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('Убегающая кнопка')
        self.setGeometry(300, 300, 800, 600)
        
        # Включаем отслеживание мыши
        self.setMouseTracking(True)
        
        self.button = QPushButton('Поймай меня!', self)
        self.button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 16px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        self.moveButtonToRandomPosition()
        
    def moveButtonToRandomPosition(self):
        # Получаем размеры кнопки и окна
        buttonWidth = self.button.width()
        buttonHeight = self.button.height()
        windowWidth = self.width()
        windowHeight = self.height()
        
        # Генерируем случайные координаты в пределах окна
        maxX = windowWidth - buttonWidth
        maxY = windowHeight - buttonHeight
        
        newX = random.randint(0, maxX)
        newY = random.randint(0, maxY)
        
        # Перемещаем кнопку
        self.button.move(newX, newY)
        
    def isCursorNearButton(self, cursorPos, sensitivity=50):
        # Проверяем, находится ли курсор рядом с кнопкой
        buttonRect = self.button.geometry()
        expandedRect = buttonRect.adjusted(-sensitivity, -sensitivity, sensitivity, sensitivity)
        print(expandedRect.contains(cursorPos))
        return expandedRect.contains(cursorPos)
        
    def mouseMoveEvent(self, event):
        cursorPos = event.pos()
        print(cursorPos, self.isCursorNearButton(cursorPos))
        if self.isCursorNearButton(cursorPos):
            self.moveButtonToRandomPosition()
        super().mouseMoveEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = RunawayButtonWidget()
    ex.show()
    sys.exit(app.exec_())
    sys.exit(app.exec_())