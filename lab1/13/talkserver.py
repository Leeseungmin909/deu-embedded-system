#!/usr/bin/env python3
import random
from PySide2 import QtCore, QtNetwork

class Server(QtNetwork.QTcpServer):
    def __init__(self, parent=None):
        super(Server, self).__init__(parent)
        self.newConnection.connect(self.newClient)
        self.clients = {}

    def newClient(self):
        socket = self.nextPendingConnection()
        socket.readyRead.connect(self.readData)
        socket.disconnected.connect(self.disconnectClient)
        self.clients[socket] = {"name": u"손님-%d" % random.randint(1, 100), "room": "로비 (Lobby)"}

    def disconnectClient(self):
        socket = self.sender()
        if socket in self.clients:
            user = self.clients[socket]
            self.sendRoom(user["room"], u">>> 서버: %s 님이 연결을 끊었습니다.\r\n" % user["name"])
            self.clients.pop(socket)

    def readData(self):
        socket = self.sender()
        line = socket.readLine().data().decode("utf-8").strip()
        if not line: return

        try:
            cmd, value = line.split(" ", 1)
            
            if cmd == "login":
                self.clients[socket]["name"] = value
                room = self.clients[socket]["room"]
                self.sendRoom(room, u">>> 서버: 환영합니다 %s님! (%s 입장)\r\n" % (value, room))
            
            elif cmd == "join":
                old_room = self.clients[socket]["room"]
                name = self.clients[socket]["name"]
                new_room = value
                
                self.sendRoom(old_room, u">>> 서버: %s 님이 다른 방으로 이동했습니다.\r\n" % name)
                
                self.clients[socket]["room"] = new_room
                self.sendRoom(new_room, u">>> 서버: %s 님이 %s에 입장했습니다.\r\n" % (name, new_room))

            elif cmd == "msg":
                room = self.clients[socket]["room"]
                message = "[%s] %s\r\n" % (self.clients[socket]["name"], value)
                self.sendRoom(room, message)
                
        except ValueError:
            pass

    def send(self, socket, message):
        socket.write(message.encode("utf-8"))

    def sendRoom(self, room, message):
        """특정 방에 있는 클라이언트들에게만 메시지 전송"""
        for s in self.clients:
            if self.clients[s]["room"] == room:
                self.send(s, message)

if __name__ == '__main__':
    import sys
    app = QtCore.QCoreApplication(sys.argv)
    serv = Server()
    port = 8080
    serv.listen(port=port)
    print("채팅 서버 실행 중 (Port: %d)..." % port)
    sys.exit(app.exec_())