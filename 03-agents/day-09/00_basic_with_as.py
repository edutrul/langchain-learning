class Connection:

    def __enter__(self):
        print("Connected")
        return "Hello Eduardo"

    def __exit__(self, exc_type, exc_value, traceback):
        print("Disconnected")


with Connection() as result:
    print(result)