from langchain_core.runnables import RunnableConfig, RunnableLambda

def text_strip(text: str) -> str:
    print("Inside strip_text: executing now")
    return text.strip()

def text_upper(text: str) -> str:
    print("Inside make_upper: executing now")
    return text.upper()



step = RunnableLambda(text_strip)
result = step.invoke("    hey how are you?  ")
print(result)
step = RunnableLambda(text_upper)
result = step.invoke(result)
print(result)