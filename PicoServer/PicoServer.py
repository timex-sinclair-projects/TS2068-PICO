import os
import socket
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QTextEdit, QLabel
from PyQt5.QtCore import QThread, pyqtSignal

PORT = 32000
HEADER_SIZE = 19

class ServerThread(QThread):
    new_command = pyqtSignal(str)
    data_summary = pyqtSignal(str)

    def run(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('0.0.0.0', PORT))
            s.listen(1)
            self.new_command.emit(f'Server started on port {PORT}')
            
            while True:
                conn, addr = s.accept()
                with conn:
                    self.new_command.emit(f'Connected by {addr}')
                    while True:
                        data = conn.recv(HEADER_SIZE)
                        if not data:
                            break
                        
                        cmd = data.decode().strip()
                        self.new_command.emit(f"Received command: {cmd}")
                        
                        # Longer command may follow, received in further packets
                        conn.settimeout(1.0)
                        try:
                            more_data = conn.recv(65535)
                            if more_data:
                                data += more_data
                        except socket.timeout:
                            pass

                        self.handle_command(cmd, data, conn)
                    self.new_command.emit(f'Disconnected by {addr}')
    
    def handle_command(self, command, data, conn):
        parts = command.split()
        if parts[0] == 'DIR':
            self.handle_dir(conn)
        elif parts[0] == 'LOAD' and len(parts) > 1:
            filename = parts[1]
            self.handle_load(filename, conn)
        elif parts[0] == 'SAVE' and len(parts) > 1:
            filename = parts[1]
            self.handle_save(filename, data, conn)
        else:
            conn.sendall(b'Invalid command')

    def handle_dir(self, conn):
        files = os.listdir('.')
        files_listing = "\n".join(files)
        conn.sendall(files_listing.encode())
        self.data_summary.emit(f"SENT: {files_listing}")

    def handle_load(self, filename, conn):
        if os.path.isfile(filename):
            with open(filename, 'rb') as f:
                data = f.read()
            conn.sendall(data)
            self.data_summary.emit(f"SENT: Loaded {filename} ({len(data)} bytes)")
        else:
            conn.sendall(b'File not found')
            self.data_summary.emit("SENT: File not found")

    def handle_save(self, filename, data, conn):
        data_length = int.from_bytes(data[13:15], byteorder='little')
        received_data = data[HEADER_SIZE:HEADER_SIZE + data_length]
        with open(filename, 'wb') as f:
            f.write(received_data)
        self.data_summary.emit(f'SAVED: {filename} ({len(received_data)} bytes)')

class ServerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

        self.server_thread = ServerThread()
        self.server_thread.new_command.connect(self.display_command)
        self.server_thread.data_summary.connect(self.display_summary)
        self.server_thread.start()

    def initUI(self):
        layout = QVBoxLayout()

        self.text_edit = QTextEdit(self)
        self.text_edit.setReadOnly(True)
        layout.addWidget(self.text_edit)

        self.quit_button = QPushButton('Quit', self)
        self.quit_button.clicked.connect(self.close)
        layout.addWidget(self.quit_button)

        self.setLayout(layout)
        self.setWindowTitle('Server GUI')
        self.setGeometry(300, 300, 400, 300)

    def display_command(self, command):
        self.text_edit.append(f"COMMAND: {command}")

    def display_summary(self, summary):
        self.text_edit.append(f"SUMMARY: {summary}")

    def closeEvent(self, event):
        self.server_thread.terminate()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = ServerApp()
    ex.show()
    sys.exit(app.exec_())
