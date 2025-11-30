import sys
from PyQt5.QtWidgets import QMainWindow, QApplication
from PyQt5.QtCore import Qt, QTimer
from PyQt5 import uic

def resource_path(relative_path):
        """Get absolute path to resource, works for dev and for PyInstaller"""
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)
        
accel = [0, 0]

class UFO(QMainWindow):
    def __init__(self):
        super().__init__()
        
        uic.loadUi('ufo.ui', self)

        self.dx = 0
        self.dy = 0
        self.acceleration = 0.5
        self.max_speed = 10
        self.deceleration = 0.9
        self.key_states = {Qt.Key_Up: False, Qt.Key_Down: False, Qt.Key_Left: False, Qt.Key_Right: False}

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_position)
        self.timer.start(17)
        
        self.action.triggered.connect(sys.exit)
        
        self.timer1 = QTimer(self)
        
        self.timer1.timeout.connect(self.autoPilotFunc)
        
        self.autoPilot.triggered.connect(self.onAutoPilotTriggered)
        
        
    def keyPressEvent(self, event):
        if event.key() in self.key_states:
            self.key_states[event.key()] = True

    def keyReleaseEvent(self, event):
        if event.isAutoRepeat():
            return
        if event.key() in self.key_states:
            self.key_states[event.key()] = False

    def update_position(self):
        if self.key_states[Qt.Key_Up]: self.dy -= self.acceleration
        if self.key_states[Qt.Key_Down]: self.dy += self.acceleration
        if self.key_states[Qt.Key_Left]: self.dx -= self.acceleration
        if self.key_states[Qt.Key_Right]: self.dx += self.acceleration

        if not self.key_states[Qt.Key_Left] and not self.key_states[Qt.Key_Right]: self.dx *= self.deceleration
        if not self.key_states[Qt.Key_Up] and not self.key_states[Qt.Key_Down]: self.dy *= self.deceleration

        self.dx = max(-self.max_speed, min(self.max_speed, self.dx))
        self.dy = max(-self.max_speed, min(self.max_speed, self.dy))

                
        x = self.frame.x() + int(self.dx)
        y = self.frame.y() + int(self.dy)
        if x in range(self.width()-self.frame.size().width()) and y in range(self.height()-self.frame.size().height()-40):
            self.frame.move(x, y)
        else:
            if x not in range(self.width()-self.frame.size().width()):                
                self.dx = 0
                x = self.frame.x() + int(self.dx)
            if y not in range(self.height()-self.frame.size().height()-40):
                self.dy = 0
                y = self.frame.y() + int(self.dy)
            self.frame.move(x, y)

    def onAutoPilotTriggered(self):
        self.timer1.start(17)
        self.autoPilotEnabled = True

        self.dx = 10
        self.dy = -10
        self.timer.stop()

    def autoPilotFunc(self):
        if any(self.key_states.values()):
            self.timer.start(17)
            self.autoPilotEnabled = False
            self.timer1.stop()
            return

        if self.frame.x() <= 0:
            self.dx = 10
        if self.frame.x() >= self.width()-self.frame.size().width():
            self.dx = -10
        if self.frame.y() <= 0:
            self.dy = 10
        if self.frame.y() >= self.height()-self.frame.size().height()-40:
            self.dy = -10
        x = self.frame.x() + int(self.dx)
        y = self.frame.y() + int(self.dy)
        print(x, y)
        self.frame.move(x, y)
        
        


        
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = UFO()
    ex.show()
    sys.exit(app.exec())
