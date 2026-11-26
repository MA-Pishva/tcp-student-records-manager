from csv import writer
from socket import AF_INET, SOCK_STREAM, socket, error
from database import Database
from threading import Thread
from json import loads, dumps


class Server:
    def __init__(self):
        self.database = Database()
        self.client_online = 0
        self.max_client = None
        self.server = None

    def start(self, max_client):
        self.max_client = max_client

        host = "127.0.0.1"
        port = 8000

        self.server = socket(AF_INET, SOCK_STREAM)
        self.server.bind((host, port))
        self.server.listen()
        print(f"Server is listening on {host}:{port}")

        while True:
            try:
                client, address = self.server.accept()
            except error as e:
                print(e)
                return

            request_thread = Thread(target=self.accept_request, args=(client,))
            request_thread.start()
            request_thread.join()

            if self.client_online > self.max_client:
                client.close()
                continue

            print(f"New connection from {address[0]}:{address[1]}")

            data = loads(client.recv(4096).decode('utf-8'))
            while not data:
                data = loads(client.recv(4096).decode('utf-8'))

            while data:
                ssn, first_name, last_name, bcn, grade_1, grade_2, grade_3, grade_4, grade_5, faculty = data.pop()
                ssn, bcn = int(ssn), int(bcn)
                grade_1, grade_2, grade_3, grade_4, grade_5 = (
                    float(grade_1), float(grade_2), float(grade_3), float(grade_4), float(grade_5)
                )
                self.database.add(ssn, first_name, last_name, bcn, grade_1, grade_2, grade_3, grade_4, grade_5, faculty)

            client_thread = Thread(target=self.client_handle, args=(client,))
            client_thread.start()

    def client_handle(self, client):
        while True:
            raw = client.recv(4096).decode('utf-8')
            if not raw:
                break
            data = loads(raw)
            if not data:
                break

            command, faculty = data

            if command == 'Average':
                response = self.database.average(faculty)
                response.insert(0, ["SSN", "Average"])

            elif command == 'Sort':
                response = self.database.sort(faculty)
                response.insert(0, ["BCN", "Sort"])

            elif command == 'Max':
                response = self.database.max(faculty)
                response.insert(0, ["First Name", "Last Name", "Max Average"])

            elif command == 'Min':
                response = self.database.min(faculty)
                response.insert(0, ["First Name", "Last Name", "Min Average"])

            elif command == "Add":
                ssn, first_name, last_name, bcn, g1, g2, g3, g4, g5, faculty = faculty
                self.database.add(ssn, first_name, last_name, bcn, g1, g2, g3, g4, g5, faculty)
                response = "Student Added."

            elif command == "Delete":
                ssn, faculty = faculty
                self.database.delete(ssn, faculty)
                response = "Student Deleted"

            elif command == "Update":
                ssn, first_name, last_name, bcn, g1, g2, g3, g4, g5, faculty = faculty
                ssn = int(ssn)
                bcn = int(bcn) if bcn != '' else ''
                g1 = float(g1) if g1 != '' else ''
                g2 = float(g2) if g2 != '' else ''
                g3 = float(g3) if g3 != '' else ''
                g4 = float(g4) if g4 != '' else ''
                g5 = float(g5) if g5 != '' else ''
                self.database.update(ssn, first_name, last_name, bcn, g1, g2, g3, g4, g5, faculty)
                response = "Student Updated"

            elif command == "Full Table":
                response = self.database.full_table(faculty)
                response.insert(0, ["SSN", "First Name", "Last Name", "BCN", "Course 1", "Course 2", "Course 3", "Course 4", "Course 5", "Faculty"])

            elif command == "CSV File":
                rows = faculty
                if rows and len(rows[0]) == 9:
                    file_name = "Students.csv"
                elif rows:
                    file_name = str(rows[0][-1]) + ".csv"
                else:
                    file_name = "Students.csv"

                with open(file_name, "w", newline="") as file:
                    csv_writer = writer(file)
                    csv_writer.writerows(rows)
                response = "CSV file created."

            elif command == 'Exit':
                self.client_online -= 1
                break

            else:
                response = "Invalid command."

            client.send(dumps(response).encode('utf-8'))

        client.close()

    def accept_request(self, client):
        if self.client_online >= self.max_client:
            print("Access Denied")
            client.send("False".encode('utf-8'))
            return

        client.send("True".encode('utf-8'))
        self.client_online += 1

    def turn_off_server(self):
        if self.server:
            self.server.close()


if __name__ == '__main__':
    max_clients = int(input("Enter the maximum number of clients allowed: "))
    server = Server()
    server.start(max_clients)
