class Book:
    pass


def process(book_class: type[Book]):
    book = book_class()
    print(book) # <__main__.Book object at 0x100726510>


process(Book)  # ✅