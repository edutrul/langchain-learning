class Connection:

    def __enter__(self):
        print("Connected")
        return "Hello Eduardo"

    def __exit__(self, exc_type, exc_value, traceback):
        print("Disconnected")


def main():
    with Connection() as result:
        print(result)


main()