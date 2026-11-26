import csv
import os
from json import dumps, loads
from socket import AF_INET, SOCK_STREAM, socket


class Client:
    def __init__(self):
        self.host = '127.0.0.1'
        self.port = 8000
        self.client = None
        self.request = None
        self.data = None
        self.connected = None

    def start(self, csvfile_path, faculty_client_name):
        try:
            self.client = socket(AF_INET, SOCK_STREAM)
            self.client.connect((self.host, self.port))
            response = self.client.recv(1024).decode('utf-8')
            if response == "False":
                self.client.close()
                self.connected = False
                return

            print(f"Connected to the server at {self.host}:{self.port}")
            self.connected = True

            file_path = csvfile_path if os.path.isabs(csvfile_path) else os.path.join(os.getcwd(), csvfile_path)
            data = list()

            with open(file_path, 'r', encoding='utf-8') as file:
                csv_reader = csv.reader(file)
                next(csv_reader)

                for row in csv_reader:
                    row.append(faculty_client_name)
                    data.append(row)

            self.client.send(dumps(data).encode('utf-8'))

            while True:
                self.request = None
                while self.request is None:
                    continue

                self.data = None

                if 'Exit' in self.request:
                    self.request.append(faculty_client_name)
                    self.client.send(dumps(self.request).encode('utf-8'))
                    break

                if len(self.request) > 1 and isinstance(self.request[1], list):
                    self.request[1].append(faculty_client_name)
                else:
                    self.request.append(faculty_client_name)

                self.client.send(dumps(self.request).encode('utf-8'))
                response = loads(self.client.recv(4096).decode('utf-8'))

                print("Server response:")
                print(response)
                self.data = response

        except ConnectionRefusedError:
            print("Connection to the server failed.")
            self.connected = False

        finally:
            if self.client:
                self.client.close()

    def set_request(self, request):
        self.request = request

    def get_data(self):
        return self.data

    def is_request_none(self):
        return self.request is None

    def is_connected(self):
        return self.connected


if __name__ == "__main__":
    client = Client()
    file_name = input("Enter the CSV file path for Faculty: ")
    faculty_name = input("Enter the Faculty name: ")
    client.start(file_name, faculty_name)
