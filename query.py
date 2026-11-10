from sentence_transformers import SentenceTransformer
import chromadb

# Load the SAME model used in embed_store.py — this is not optional,
# it must match or the vectors won't be comparable

model = SentenceTransformer('all-MiniLM-L6-v2')

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("research_papers")

#----Retrival function-----

def retrieve(question, n_results=5):
    """
    Takes a question string and returns the top n_results most similar chunks from the Chroma collection.
    """
    # Embed the question into a vector and convert to a list
    question_embedding = model.encode(question).tolist()

    # Query the Chroma collection for the most similar chunks
    results = collection.query(
        query_embeddings=[question_embedding],
         # how many of the closest chunks to return
        n_results=n_results
    )

    return results


#----Generation with LLM (OLLAMA)-----

import ollama

def generate_answer(question, results):
    """
    Takes a question string and the results from the retrieve function,
    and generates an answer using the Ollama LLM.
    """
    documents = results["documents"][0] # chunk text
    metadatas = results["metadatas"][0] # source info
    
    # Build one block of context text, labeling each chunk with its source.
    # This is what lets the model (and you) know which paper each piece came from.
    context_parts = []
    for doc, meta in zip(documents, metadatas):
        context_parts.append(f"[Source: {meta['source']}]\n{doc}")

    context = "\n\n".join(context_parts)
    # join all labeled chunks into one big string, separated by blank lines

    prompt = f"""Here are relevant excerpts from research papers:

{context}

Question: {question}

Answer using only the information in these excerpts. If the excerpts don't 
contain enough information to answer, say so explicitly rather than guessing. 
Cite which source(s) support each claim, using the [Source: ...] labels above."""

    response = ollama.chat(
        model='llama3.1',
        messages=[{"role": "user", "content": prompt}]
    )

    return response['message']['content']
    # this is the actual generated answer text


#------test-----
if __name__ == "__main__":
    question = "What helps to make an inclusive workplace?"

    results = retrieve(question)
    answer = generate_answer(question, results)

    print(f"Question: {question}\n")
    print(f"Answer:\n{answer}")