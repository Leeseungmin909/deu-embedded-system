import sys
from PySide2 import QtCore, QtWidgets, QtNetwork

class ConnectDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(ConnectDialog, self).__init__(parent)
        self.setWindowTitle("서버 연결")
        self.resize(250, 120)

        layout = QtWidgets.QVBoxLayout(self)
        form_layout = QtWidgets.QFormLayout()

        self.serverInput = QtWidgets.QLineEdit("localhost")
        self.portInput = QtWidgets.QLineEdit("8080")
        self.nameInput = QtWidgets.QLineEdit("user1")

        form_layout.addRow("Server:", self.serverInput)
        form_layout.addRow("Port:", self.portInput)
        form_layout.addRow("Name:", self.nameInput)
        layout.addLayout(form_layout)

        button_layout = QtWidgets.QHBoxLayout()
        self.okBtn = QtWidgets.QPushButton("Connect")
        button_layout.addStretch()
        button_layout.addWidget(self.okBtn)
        layout.addLayout(button_layout)

        self.okBtn.clicked.connect(self.accept)

class TalkWindow(QtWidgets.QWidget):
    def __init__(self):
        super(TalkWindow, self).__init__()
        self.setWindowTitle("채팅 프로그램")
        self.resize(600, 500)

        # 네트워크 및 상태 설정
        self.socket = QtNetwork.QTcpSocket(self)
        self.socket.readyRead.connect(self.readData)
        self.name = ""
        
        self.rooms = ["로비 (Lobby)", "1번 방", "2번 방", "3번 방", "4번 방", "5번 방"]
        self.chat_histories = {room: "" for room in self.rooms}
        self.current_room = "로비 (Lobby)"

        main_layout = QtWidgets.QHBoxLayout(self)

        left_layout = QtWidgets.QVBoxLayout()
        
        channel_label = QtWidgets.QLabel("채널 목록")
        channel_label.setAlignment(QtCore.Qt.AlignCenter)
        left_layout.addWidget(channel_label)

        for room in self.rooms:
            btn = QtWidgets.QPushButton(room)
            btn.setMinimumHeight(35)
            btn.clicked.connect(lambda checked=False, r=room: self.changeRoom(r))
            left_layout.addWidget(btn)

        left_layout.addStretch() 
        
        left_widget = QtWidgets.QWidget()
        left_widget.setLayout(left_layout)
        left_widget.setFixedWidth(120) 

        right_layout = QtWidgets.QVBoxLayout()

        self.topLabel = QtWidgets.QLabel("현재: " + self.current_room)
        self.topLabel.setAlignment(QtCore.Qt.AlignCenter)
        right_layout.addWidget(self.topLabel)

        self.chatDisplay = QtWidgets.QTextEdit()
        self.chatDisplay.setReadOnly(True)
        right_layout.addWidget(self.chatDisplay)

        bottom_layout = QtWidgets.QHBoxLayout()
        self.msgInput = QtWidgets.QLineEdit()
        self.msgInput.setPlaceholderText("메시지 입력...")
        self.sendBtn = QtWidgets.QPushButton("전송")
        
        bottom_layout.addWidget(self.msgInput)
        bottom_layout.addWidget(self.sendBtn)

        right_layout.addLayout(bottom_layout)

        self.sendBtn.clicked.connect(self.sendMessage)
        self.msgInput.returnPressed.connect(self.sendMessage)

        main_layout.addWidget(left_widget)
        main_layout.addWidget(QtWidgets.QWidget(self), stretch=1) # 임시 스페이서
        
        right_widget = QtWidgets.QWidget()
        right_widget.setLayout(right_layout)
        main_layout.replaceWidget(main_layout.itemAt(1).widget(), right_widget)

        QtCore.QTimer.singleShot(0, self.showConnectDialog)

    def showConnectDialog(self):
        dialog = ConnectDialog(self)
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            server = dialog.serverInput.text()
            port = int(dialog.portInput.text())
            self.name = dialog.nameInput.text()
            
            self.setWindowTitle(f"채팅 프로그램 - {self.name}")

            self.socket.connectToHost(server, port)
            if self.socket.waitForConnected(1000):
                self.socket.write(f"login {self.name}\r\n".encode("utf-8"))
            else:
                QtWidgets.QMessageBox.critical(self, "오류", "서버 연결에 실패했습니다.")
                sys.exit()
        else:
            sys.exit() 

    def changeRoom(self, new_room):
        if self.current_room == new_room:
            return 

        self.chat_histories[self.current_room] = self.chatDisplay.toHtml()
        
        self.current_room = new_room
        self.topLabel.setText("현재: " + new_room)
        
        self.chatDisplay.setHtml(self.chat_histories[new_room])
        
        self.socket.write(f"join {new_room}\r\n".encode("utf-8"))

    # 데이터 수신 함수
    def readData(self):
        message = self.socket.readLine().data().decode("utf-8").strip()
        if message:
            self.chatDisplay.append(message)

    # 메시지 전송 함수
    def sendMessage(self):
        text = self.msgInput.text().strip()
        if text:
            send_msg = f"msg {text}\r\n"
            self.socket.write(send_msg.encode("utf-8"))
            self.msgInput.clear()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = TalkWindow()
    window.show()
    sys.exit(app.exec_())