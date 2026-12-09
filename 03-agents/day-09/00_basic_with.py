class Connection:

    def __init__(self):
        print("Object initialized -- When the object is initialized")

    def __enter__(self):
        print("Connected -- When entering the with block")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print("Disconnected -- When leaving the with block")


conn = Connection()

print("Before with")

with conn:
    print("  Doing something")

print("After with")
print(conn)