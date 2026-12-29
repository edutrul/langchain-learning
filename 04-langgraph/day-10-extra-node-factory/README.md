# Day 10 extra — Node factory and custom retriever

Purpose: see how a node gets something besides the state (here, a retriever), and why a
custom retriever implements a method that your code never calls by name.

```bash
python 04-langgraph/day-10-extra-node-factory/node_factory.py
```

```text
build_graph(retriever)
  └─ make_retrieve(retriever)      factory: runs once, returns the node
       └─ retrieve(state)          node: runs on every question
            └─ retriever.invoke()  BaseRetriever, from LangChain
                 └─ _get_relevant_documents()   your code
```

In a real project, a database search takes the place of `FixedArticleRetriever`.

## Exercise

Add a second node built with a factory, and pass it something other than a retriever.
