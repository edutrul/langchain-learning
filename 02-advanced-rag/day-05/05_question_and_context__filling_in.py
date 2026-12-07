
"""
Objective: Understand how RunnablePassthrough.assign()
prepares data for ChatPromptTemplate placeholders.
"""

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough


# STEP 1: Prepare documents.

documents = [
    Document(
        page_content="Download CSV reports from the exports screen.",
        metadata={"source": "exports.txt"}
    ),
    Document(
        page_content="Exported reports expire after seven days.",
        metadata={"source": "retention.txt"}
    )
]


# STEP 2: Prepare the input dictionary.

request = {
    "question": "How do I download a CSV report?",
    "documents": documents
}


# STEP 3: Define functions to extract information.

def get_context(state):
    return "\n".join(
        document.page_content
        for document in state["documents"]
    )


def get_sources(state):
    return ", ".join(
        document.metadata["source"]
        for document in state["documents"]
    )


# STEP 4: Enrich the input dictionary.

prepare_data = RunnablePassthrough.assign(
    context=get_context,
    sources=get_sources
)


# STEP 5: Define the prompt with placeholders.

prompt = ChatPromptTemplate.from_template("""
You are a customer support assistant.

Question:
{question}

Context:
{context}

Sources:
{sources}

Answer the question using the provided context.
""")


# CASE 1: Inspect the enriched dictionary.

print("\n=== CASE 1: ENRICHED DICTIONARY ===")

result = prepare_data.invoke(request)

print(result)


# CASE 2: Compose the complete pipeline.

print("\n=== CASE 2: FORMATTED PROMPT ===")

pipeline = prepare_data | prompt

result = pipeline.invoke(request)

print(result.to_string())

print("\nOUTPUT TYPE:")
print(type(result).__name__)
