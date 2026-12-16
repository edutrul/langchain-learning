def connect(host, port, *, timeout):
    print(host, port, timeout)


connect("localhost", 5432, timeout=10)  # ✅