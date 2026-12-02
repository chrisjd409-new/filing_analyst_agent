import chromadb

client = chromadb.PersistentClient(path='data/chroma_db')
apple_10k = client.get_collection(name='apple_10k')


question = "What is apple's net total sales "
results = apple_10k.query(query_texts=question, n_results=5)


# check ids and documents
ids = results['ids'][0]
documents = results['documents'][0]

chunks_labeled = [f"[{chunk_id}]\n{doc}" for chunk_id, doc in zip(ids, documents)]
context = "\n\n".join(chunks_labeled)
print(context)