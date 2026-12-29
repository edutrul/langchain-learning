# Día 10 extra — Fábrica de nodos y retriever propio

Propósito: ver cómo un nodo recibe algo además del state (aquí, un retriever), y por qué un
retriever propio implementa un método que tu código nunca llama por su nombre.

Léelos en este orden:

```bash
python 04-langgraph/day-10-extra-node-factory/without_retriever.py   # sin retriever: se entrega la función
python 04-langgraph/day-10-extra-node-factory/with_retriever.py        # con retriever: hace falta una fábrica
```

```text
build_graph(retriever)
  └─ make_retrieve(retriever)      fábrica: corre una vez, devuelve el nodo
       └─ retrieve(state)          nodo: corre en cada pregunta
            └─ retriever.invoke()  BaseRetriever, de LangChain
                 └─ _get_relevant_documents()   tu código
```

En un proyecto real, una búsqueda en la base de datos ocupa el lugar de `FixedArticleRetriever`.

## Ejercicio

Agrega un segundo nodo creado con una fábrica, y pásale algo que no sea un retriever.
