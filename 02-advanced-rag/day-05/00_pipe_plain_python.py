# Python calls __or__ when we use | on an object of this class.
# We decide what that method does. Here, it simply joins two words.
class Word:
    def __init__(self, text):
        self.text = text

    def __or__(self, other):
        return self.text + " [YAYTHISIIS POSSIBLE THANKS to __or__ ] " + other.text


first = Word("Hello")
second = Word("Eduardo")

print(first | second)          # Hello Eduardo

# The same operation, written as an ordinary method call:
print(first.__or__(second))    # Hello Eduardo

# | has no built-in meaning of "connect steps".
# Our class makes it join words; LangChain makes it connect components.
