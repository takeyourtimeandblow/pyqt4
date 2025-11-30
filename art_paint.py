import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget
from PyQt5.QtGui import QPainter, QPen, QColor, QPixmap, QPolygonF, QCursor
from PyQt5.QtCore import Qt, QPoint, QRect, QSize, QPointF

class DrawingProgram(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple Drawing Program")
        self.setGeometry(100, 100, 800, 600)

        self.image = QPixmap(self.size())
        self.image.fill(Qt.white)  # Initialize with a white background

        self.drawing = False
        self.last_point = QPoint()
        self.pen_color = Qt.black
        self.pen_width = 3

        self.c_x = 0
        self.c_y = 0


    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.image)

    #def mouseMoveEvent(self, event):
        # event.pos() returns the local coordinates within this widget
        #self.c_x = event.pos().x()
        #self.c_y = event.pos().y()
        #print(f"Local coordinates: X={self.c_x}, Y={self.c_y}")

    def keyPressEvent(self, event):
        global_pos = QCursor.pos()        
        local_pos = self.mapFromGlobal(global_pos)
        self.c_x, self.c_y = local_pos.x(), local_pos.y()
        
        if event.key() == Qt.Key_Space:
            painter = QPainter(self.image) 
            points = [
                QPointF(self.c_x, self.c_y+10),
                QPointF(self.c_x-10, self.c_y),
                QPointF(self.c_x+10, self.c_y)
            ]
            polygon = QPolygonF(points)

            painter.drawPolygon(polygon)
            self.update() # Trigger repaint

    def keyReleaseEvent(self, event):
        if event.isAutoRepeat():
            return

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            painter = QPainter(self.image)
            #painter.setPen(QPen(self.pen_color, self.pen_width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawRect(QRect(event.pos().x()-10, event.pos().y()-10, 20, 20))
        elif event.button() == Qt.LeftButton:
            painter = QPainter(self.image)
            painter.drawEllipse(QRect(event.pos().x()-10, event.pos().y()-10, 20, 20))
        self.update() # Trigger repaint

    #def mouseReleaseEvent(self, event):
     #   if event.button() == Qt.LeftButton:
      #      self.drawing = False

    # Methods for changing pen color, size, saving, clearing (not shown for brevity)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DrawingProgram()
    window.show()
    sys.exit(app.exec_())
