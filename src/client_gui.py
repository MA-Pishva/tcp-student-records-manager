import os
import sys
from threading import Thread
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QApplication, QDialog, QFormLayout, QLineEdit, QVBoxLayout, QPushButton, QMainWindow,
    QWidget, QComboBox, QTabWidget, QLabel, QGridLayout, QTableWidget, QTableWidgetItem,
    QMessageBox, QFileDialog
)
from client import Client


class GUI(QDialog):
    def __init__(self, parent=None):
        super(GUI, self).__init__(parent)
        self.success_label = None
        self.select_csv_button = None
        self.csv_label = None
        self.originalPalette = QApplication.palette()
        self.client = Client()
        self.client_window = None
        self.formLayout = QFormLayout()
        self.facultyLineEdit = QLineEdit()
        self.file_name = None

        mainLayout = QVBoxLayout()
        self.setLayout(mainLayout)

        self.setWindowTitle("Client")
        self.change_style('Fusion')

        self.create_form_layout()
        mainLayout.addLayout(self.formLayout)

        self.connectButton = QPushButton("Connect to Server")
        self.connectButton.setStyleSheet("QPushButton:hover { background-color: green; }")
        self.connectButton.clicked.connect(self.start_client)
        mainLayout.addWidget(self.connectButton)
        mainLayout.addStretch(1)

    @staticmethod
    def change_style(styleName):
        QApplication.setStyle(styleName)

    def create_form_layout(self):
        self.setAcceptDrops(True)

        self.csv_label = QLabel(self)
        self.csv_label.setText("Drop CSV file here")
        self.csv_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.csv_label.setFixedSize(200, 200)
        self.csv_label.setStyleSheet("border: 2px solid black")

        self.select_csv_button = QPushButton("Select CSV file", self)
        self.select_csv_button.setFixedSize(200, 50)
        self.select_csv_button.clicked.connect(self.selectCSV)

        self.success_label = QLabel(self)
        self.success_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.formLayout.addRow("Faculty Name:", self.facultyLineEdit)
        self.formLayout.addRow(self.csv_label, self.select_csv_button)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.toLocalFile().endswith('.csv'):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event: QDropEvent):
        for url in event.mimeData().urls():
            local_path = url.toLocalFile()
            if local_path.endswith('.csv'):
                self.showSuccess()
                self.file_name = local_path
                event.acceptProposedAction()
                return
        event.ignore()

    def selectCSV(self):
        file_dialog = QFileDialog()
        file_dialog.setNameFilter("CSV files (*.csv)")
        file_dialog.setDefaultSuffix("csv")
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        if file_dialog.exec() == QFileDialog.DialogCode.Accepted:
            selected_files = file_dialog.selectedFiles()
            if selected_files[0].endswith('.csv'):
                self.showSuccess()
                self.file_name = selected_files[0]

    def showSuccess(self):
        self.csv_label.hide()
        self.select_csv_button.hide()
        self.success_label.setText("CSV file uploaded successfully")
        self.success_label.setFixedSize(250, 250)
        self.formLayout.addRow(self.success_label)
        self.success_label.show()

    def start_client(self):
        file_name = self.file_name
        faculty_name = self.facultyLineEdit.text().strip()

        if not file_name or not faculty_name:
            self.show_error_dialog("Missing Input", "Please select a CSV file and enter a Faculty name.")
            return

        client_thread = Thread(target=self.client.start, args=(file_name, faculty_name), daemon=True)
        client_thread.start()

        while self.client.is_connected() is None:
            continue

        if self.client.is_connected() is False:
            self.show_error_dialog("Connection Failed", "Could not connect or maximum number of clients reached.")
            return

        self.hide()
        self.client_window = ClientWindow(self.client)
        self.client_window.show()
        self.client_window.activateWindow()

    def show_error_dialog(self, header, message):
        error_dialog = QMessageBox.critical(self, header, message, buttons=QMessageBox.StandardButton.Ok)
        if error_dialog == QMessageBox.StandardButton.Ok:
            self.close()


class ClientWindow(QMainWindow):
    def __init__(self, client_pointer, parent=None):
        super(ClientWindow, self).__init__(parent)
        self.setWindowTitle("Client")
        self.resize(650, 420)
        self.line_edit_values = {}
        self.selected_item = ""
        self.client = client_pointer
        self.tableWidget = QTableWidget()
        self.data = None
        self.tableTab = None

        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)

        layout = QGridLayout(centralWidget)

        self.comboBox = QComboBox()
        self.comboBox.addItems(["Average", "Sort", "Max", "Min", "Add", "Delete", "Update", "Full Table", "CSV File"])
        layout.addWidget(self.comboBox, 0, 0, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        self.lineEditLabels = [
            "SSN", "First Name", "Last Name", "BCN",
            "Course 1", "Course 2", "Course 3", "Course 4", "Course 5"
        ]
        self.lineEdits = []
        for i, label in enumerate(self.lineEditLabels):
            lineEdit = QLineEdit()
            lineEdit.setPlaceholderText(label)
            lineEdit.setEnabled(False)
            layout.addWidget(lineEdit, i + 1, 0)
            self.lineEdits.append(lineEdit)

        tabWidget = QTabWidget()
        layout.addWidget(tabWidget, 0, 1, len(self.lineEditLabels) + 2, 1)

        self.tableTab = QWidget()
        connectionTab = QWidget()
        tabWidget.addTab(self.tableTab, "Table")
        tabWidget.addTab(connectionTab, "Connection Info")

        tableLayout = QVBoxLayout(self.tableTab)
        tableLabel = QLabel("Table Info")
        tableLayout.addWidget(tableLabel, alignment=Qt.AlignmentFlag.AlignCenter)
        tableLayout.addWidget(self.tableWidget)

        connectionLayout = QVBoxLayout(connectionTab)
        connectionLabel = QLabel("Connected to 127.0.0.1:8000")
        connectionLayout.addWidget(connectionLabel, alignment=Qt.AlignmentFlag.AlignCenter)

        self.executeButton = QPushButton("Execute")
        self.executeButton.setStyleSheet("QPushButton:hover { background-color: green; }")
        layout.addWidget(self.executeButton, len(self.lineEditLabels) + 1, 0,
                         alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        exitButton = QPushButton("Exit")
        exitButton.setStyleSheet("QPushButton:hover { background-color: red; }")
        layout.addWidget(exitButton, len(self.lineEditLabels) + 2, 0,
                         alignment=Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignLeft)

        self.executeButton.clicked.connect(self.executeClicked)
        exitButton.clicked.connect(self.exit_clicked)
        self.comboBox.currentIndexChanged.connect(self.comboBoxIndexChanged)

    def exit_clicked(self):
        self.close()
        os._exit(0)

    def executeClicked(self):
        request = list()
        self.selected_item = self.comboBox.currentText()
        self.tableWidget.clearContents()

        for line_edit in self.lineEdits:
            label = line_edit.placeholderText()
            value = line_edit.text().strip()
            self.line_edit_values[label] = value

        request.append(self.selected_item)
        if "Update" in request or "Add" in request or "Delete" in request:
            request.append([])
            if "Delete" in request:
                request[1].append(self.line_edit_values["SSN"])
            else:
                for label in self.lineEditLabels:
                    request[1].append(self.line_edit_values[label])
        elif "CSV File" in request:
            request.append(self.data if self.data else [])

        for line_edit in self.lineEdits:
            line_edit.clear()

        self.client.set_request(request)

        if any(cmd in request for cmd in ("Max", "Min", "Average", "Sort", "Full Table")):
            while self.client.get_data() is None:
                continue
            self.set_data(self.client.get_data())
            self.updateTable(self.data)

    def set_data(self, data):
        self.data = data

    def updateTable(self, data):
        if not data or not isinstance(data, list):
            return
        num_rows = len(data) - 1
        num_columns = len(data[0])
        self.tableWidget.setRowCount(num_rows)
        self.tableWidget.setColumnCount(num_columns)

        headers = data[0]
        self.tableWidget.setHorizontalHeaderLabels(headers)

        for row in range(1, num_rows + 1):
            for col in range(num_columns):
                item = QTableWidgetItem(str(data[row][col]))
                self.tableWidget.setItem(row - 1, col, item)

        self.tableWidget.resizeColumnsToContents()
        self.tableWidget.resizeRowsToContents()
        self.tableWidget.show()

    def comboBoxIndexChanged(self, index):
        if index in [0, 1, 2, 3, 7, 8]:
            for lineEdit in self.lineEdits:
                lineEdit.setEnabled(False)
        elif index in [4, 6]:
            for lineEdit in self.lineEdits:
                lineEdit.setEnabled(True)
        elif index == 5:
            self.lineEdits[0].setEnabled(True)
            for lineEdit in self.lineEdits[1:]:
                lineEdit.setEnabled(False)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    gallery = GUI()
    gallery.show()
    sys.exit(app.exec())
