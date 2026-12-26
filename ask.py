import os
import chromadb
from dotenv import load_dotenv
from anthropic import Anthropic

# setup: runs once
load_dotenv()
claude = Anthropic(api_key=os.getenv("anthropic_api_key"))

client = chromadb.PersistentClient(path='data/chroma_db')
apple_10k = client.get_collection(name='apple_10k')


def ask(question):
    # search for the 5 closest chunks
    results = apple_10k.query(query_texts=question, n_results=5)

    # get ids and documents
    ids = results['ids'][0]
    documents = results['documents'][0]

    # build the context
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

    # call Claude
    response = claude.messages.create(
        model="claude-haiku-5-5",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )

    # return the answer text
    for block in response.content:
        if block.type == "text":
            return block.text


if __name__ == "__main__":
    print(ask("What were Apple's total net sales?"))


