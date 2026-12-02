import os
import chromadb
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
claude = Anthropic(api_key=os.getenv("anthropic_api_key"))

client = chromadb.PersistentClient(path='data/chroma_db')
apple_10k = client.get_collection(name='apple_10k')


question = "What was samsung's net sales?"
results = apple_10k.query(query_texts=question, n_results=5)


# check ids and documents
ids = results['ids'][0]
documents = results['documents'][0]

chunks_labeled = [f"[{chunk_id}]\n{doc}" for chunk_id, doc in zip(ids, documents)]
context = "\n\n".join(chunks_labeled)


# build the prompt
prompt = f"""Answer the question using only the context given. Do not use outside knowledge.
Cite each fact with the chunk ID in double brackets, for example [[apple_10k_205]].
If the answer is not in the context, reply "not found".

Context:
{context}

Question:
{question}
"""



# Calling claude
response = claude.messages.create(
    model="claude-haiku-5-5",
    max_tokens=500,
    messages=[{"role": "user", "content":prompt}],
)

for block in response.content:
    if block.type == "text":
        print(block.text)