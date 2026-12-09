class Connection:

    def connect(self):
        print("Connected")

    def disconnect(self):
        print("Disconnected")


conn = Connection()

conn.connect()
print("Doing something")
conn.disconnect()