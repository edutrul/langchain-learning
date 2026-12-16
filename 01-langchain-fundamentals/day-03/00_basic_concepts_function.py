def connect(host, port):
    print(host, port)


connect("localhost", 5432)  # ✅
connect(host="localhost", port=5432)  # ✅r