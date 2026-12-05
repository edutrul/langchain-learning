def numbers():
    count = 0

    while True:
        count += 1
        yield count


result = numbers()

print("=== Generator: start at 1 and add 1 on each next() call ===")
print("Each line below is the next yielded integer (16 requests):")
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
print(next(result))
