import sys
import os
import signal
import psutil
from threading import Thread
from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QPushButton, QWidget, QGroupBox, QSpinBox
)
from server import Server


class ServerGUI(QDialog):
    def __init__(self, parent=None):
        super(ServerGUI, self).__init__(parent)

        self.spinBox = None
        self.bottomRightGroupBox = None
        self.runServerButton = None
        self.serverWindow = None
        self.createBottomRightGroupBox()
        self.createRunServerButton()

        mainLayout = QVBoxLayout()
        mainLayout.addWidget(self.bottomRightGroupBox)
        mainLayout.addWidget(self.runServerButton)
        self.setLayout(mainLayout)

        self.setWindowTitle("Server Configuration")
        self.changeStyle('Fusion')

        self.server = Server()

    @staticmethod
    def changeStyle(styleName):
        QApplication.setStyle(styleName)

    def createBottomRightGroupBox(self):
        self.bottomRightGroupBox = QGroupBox("Number of clients")
        self.spinBox = QSpinBox(self.bottomRightGroupBox)
        self.spinBox.setValue(1)
        self.spinBox.setMinimum(1)

        layout = QVBoxLayout()
        layout.addWidget(self.spinBox)
        self.bottomRightGroupBox.setLayout(layout)

    def createRunServerButton(self):
        self.runServerButton = QPushButton("Run Server")
        self.runServerButton.clicked.connect(self.openServerWindow)
        self.runServerButton.setStyleSheet("""
            QPushButton {
                background-color: rgb(220, 220, 220);
                color: black;
                font-weight: bold;
                padding: 6px 12px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #4CAF50;
                color: white;
            }
        """)

    def runServer(self):
        max_clients = self.spinBox.value()
        server_thread = Thread(target=self.server.start, args=(max_clients,), daemon=True)
        server_thread.start()

    def openServerWindow(self):
        self.runServer()
        self.setEnabled(False)

        app = QApplication.instance()
        app.setStyle("Fusion")
        app.setStyleSheet("QApplication { background-color: #333333; }")

        self.serverWindow = QWidget()
        self.serverWindow.setWindowTitle("Server Window")
        self.serverWindow.setStyleSheet("""
            QWidget {
                background-color: #333333;
                color: white;
            }
            QPushButton {
                background-color: #222222;
                color: white;
                font-weight: bold;
                padding: 6px 12px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #FF0000;
                color: white;
            }
        """)

        turnOffButton = QPushButton("Turn off Server", self.serverWindow)
        turnOffButton.setGeometry(10, 10, 150, 30)

        self.serverWindow.show()
        turnOffButton.clicked.connect(self.closeServerWindow)
        self.close()

    def closeServerWindow(self):
        self.server.turn_off_server()
        self.serverWindow.close()
        self.setEnabled(True)
        QApplication.quit()
        pid = self.get_process_pid_by_port(8000)
        if pid:
            os.kill(pid, signal.SIGTERM)

    @staticmethod
    def get_process_pid_by_port(port):
        for conn in psutil.net_connections():
            if conn.status == 'LISTEN' and conn.laddr.port == port:
                return conn.pid
        return None


if __name__ == '__main__':
    app = QApplication(sys.argv)
    gallery = ServerGUI()
    gallery.show()
    sys.exit(app.exec())
