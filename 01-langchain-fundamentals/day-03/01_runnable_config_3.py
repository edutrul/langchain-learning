from langchain_core.runnables import RunnableConfig, RunnableLambda, RunnableSequence
from langchain_core.runnables.base import RunnableLike


def text_strip(text: str) -> str:
    print("Inside strip_text: executing now")
    return text.strip()

def text_upper(text: str) -> str:
    print("Inside make_upper: executing now")
    return text.upper()


# runnable_1 = RunnableLambda(add_one)
# runnable_2 = RunnableLambda(mul_two)
# sequence = runnable_1.pipe(runnable_2)
# Or equivalently:
# sequence = runnable_1 | runnable_2
# sequence = RunnableSequence(first=runnable_1, last=runnable_2)


runnable__text_strip = RunnableLambda(text_strip)
runnable__text_upper = RunnableLambda(text_upper)
runnable_sequence = runnable__text_strip | runnable__text_upper
result = runnable_sequence.invoke("    hey how are you?  ")
print(result)

# same as
print("")

runnable__text_strip = RunnableLambda(text_strip)
runnable__text_upper = RunnableLambda(text_upper)
result = runnable__text_strip.pipe(runnable__text_upper).invoke("    hey how are you?  ")
print(result)

# same as
print("")

runnable_sequence = RunnableSequence(RunnableLambda(text_strip), RunnableLambda(text_upper))
result = runnable_sequence.invoke("    hey how are you?  ")
print(result)

# same as
print("")

runnable_sequence = RunnableSequence(first=runnable__text_strip, last=runnable__text_upper)
result = runnable_sequence.invoke("    hey how are you?  ")
print(result)

