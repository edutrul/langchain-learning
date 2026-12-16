def add(a, b, c):
    return a + b + c


numbers = (4, 5, 6)

print(add(*numbers)) # add(4, 5, 6) this is unpacking.

print( *(numbers) )

print( (2, 3, 4) )

print( *(2, 3, 4) )

