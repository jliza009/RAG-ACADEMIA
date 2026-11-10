from sentence_transformers import SentenceTransformer
import chromadb
# chromadb is the vector database library

# Load the embedding model once, when the file starts.
# This downloads/loads the model into memory so we can reuse it below.
model = SentenceTransformer('all-MiniLM-L6-v2')


def embed_chunks(chunks):
    """
    Takes the list of chunk dictionaries and adds an 'embedding' field to each one.
    """
    texts = [chunk["text"] for chunk in chunks]
    # pull out just the text from every chunk into one list

    embeddings = model.encode(texts)
    # embed the whole batch at once — faster than one at a time

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding
        # attach the vector onto the same dictionary

    return chunks



#---Chroma----



client = chromadb.PersistentClient(path="./chroma_db")
# "Persistent" means it saves to disk (in a folder called chroma_db),
# not just in memory — so your data survives after the script ends.
# path="./chroma_db" creates that folder in your project directory if it doesn't exist yet.

collection = client.get_or_create_collection("research_papers")
# a "collection" is like a table in a normal database —
# a named group of related vectors.
# get_or_create means: if it already exists, reuse it; if not, make it.

def store_chunks(chunks, collection):
    """
    Takes the list of chunk dictionaries and stores them in the Chroma collection.
    """
    collection.add(
        documents=[chunk["text"] for chunk in chunks],
        # the actual text of each chunk — Chroma stores this alongside the vector
        # so you can retrieve the readable text later, not just numbers

        embeddings=[chunk["embedding"].tolist() for chunk in chunks],
        # the vector representation of each chunk — Chroma stores this for similarity search
         # the vectors themselves. .tolist() converts them from NumPy arrays
        
        ids=[chunk["chunk_id"] for chunk in chunks],
        # a unique identifier for each chunk — Chroma uses this to keep track of them

        metadatas=[{"source": chunk["source"]} for chunk in chunks],
        # any extra information you want to store alongside the chunk.
        # this is what lets you say
        # "this answer came from paper X" later, for citations
   )


if __name__ == "__main__":
    from extract_chunk import extract_all_papers, chunk_all_papers

    papers = extract_all_papers("papers")
    all_chunks = chunk_all_papers(papers)
    all_chunks = embed_chunks(all_chunks)

    print(f"Embedded {len(all_chunks)} chunks")

    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection("research_papers")

    store_chunks(all_chunks, collection)

    print(f"Stored {collection.count()} chunks in Chroma")
    # collection.count() asks Chroma how many items it actually has stored —
    # a good sanity check that everything made it in