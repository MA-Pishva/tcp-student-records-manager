# Multi-Client TCP Student Records Manager (PyQt6 & SQLite)

A client-server desktop application built in Python using **TCP sockets (`socket`)**, **multithreading (`threading`)**, **SQLite (`sqlite3`)**, and **PyQt6**. Multiple concurrent faculty clients can connect to a central server, upload student grade records from CSV files, and execute remote database queries and CRUD operations through a dark-themed PyQt6 GUI.

## Features

- **Concurrent Multi-Client TCP Server (`server.py`, `server_gui.py`):**
  - Accepts TCP socket connections on `127.0.0.1:8000` with configurable maximum concurrent client limits via a PyQt6 server control panel.
  - Spawns dedicated worker threads per connected client using JSON-encoded request/response messaging.
- **SQLite Persistence Layer (`database.py`):**
  - Stores student records (`SSN`, `first_name`, `last_name`, `BCN`, `course_1`–`course_5`, `faculty`) in `University.db` with faculty-level data isolation.
  - Supports `Add`, `Update`, `Delete`, `Full Table`, `Average`, `Sort`, `Max` GPA, and `Min` GPA queries.
- **Drag-and-Drop PyQt6 Client (`client.py`, `client_gui.py`):**
  - Supports both drag-and-drop and file-dialog selection of faculty CSV datasets (`sample_data/Dataset_1.csv`–`Dataset_4.csv`).
  - Displays query results in a dynamic `QTableWidget` and exports queried tables back to local `.csv` files.

## Project Structure

```text
tcp-student-records-manager/
├── .gitignore
├── requirements.txt
├── README.md
├── src/
│   ├── server.py                # Multi-threaded TCP socket server & JSON command router
│   ├── server_gui.py            # PyQt6 server launcher & active server window
│   ├── client.py                # TCP socket client & background request dispatcher
│   ├── client_gui.py            # PyQt6 drag-and-drop CSV uploader & query dashboard
│   └── database.py              # Thread-safe SQLite CRUD & aggregation queries
└── sample_data/
    ├── Dataset_1.csv
    ├── Dataset_2.csv
    ├── Dataset_3.csv
    └── Dataset_4.csv
```

## Getting Started

### Prerequisites
- Python 3.10+
- `PyQt6` and `psutil`

### Installation & Run
```bash
pip install -r requirements.txt

# 1. Start the Server GUI (set max clients and click "Run Server")
cd src
python server_gui.py

# 2. In a separate terminal, start one or more Client GUIs
cd src
python client_gui.py
```
