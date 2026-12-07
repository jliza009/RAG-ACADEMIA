# RAG Academia

**RAG Academia** is a local Retrieval-Augmented Generation (RAG) application for exploring academic research about neurodiversity in the workplace.

The project extracts text from PDF papers, splits the text into overlapping chunks, creates vector embeddings with Sentence Transformers, stores them in Chroma, and uses an Ollama-hosted LLM to answer questions from the retrieved context.

## Features

- PDF text extraction from a local research corpus
- 1,000-character text chunks with 200-character overlap
- Semantic search using the `all-MiniLM-L6-v2` embedding model
- Persistent vector storage with Chroma
- Grounded answers from retrieved paper excerpts
- Source filenames and text previews in the Streamlit interface
- A command-line query example
- Fully local RAG components (no hosted LLM API is required)

## How It Works

```text
PDF files
   |
   v
PyMuPDF text extraction
   |
   v
Text chunking (1,000 characters, 200-character overlap)
   |
   v
all-MiniLM-L6-v2 embeddings
   |
   v
Chroma persistent vector database
   |
   +----> Semantic retrieval for a user question
                    |
                    v
             Ollama / llama3.1
                    |
                    v
             Grounded answer with source citations
```

1. `extract_chunk.py` reads the PDF files from `papers/`.
2. `embed_store.py` creates embeddings and stores the text, vectors, and source metadata in `chroma_db/`.
3. `query.py` embeds a question, retrieves the five closest chunks, and sends that context to `llama3.1` through Ollama.
4. `app.py` provides a Streamlit web interface for asking questions and inspecting retrieved sources.

## Project Structure

```text
RAG ACADEMIA/
|-- app.py                 # Streamlit web application
|-- extract_chunk.py       # PDF extraction and text chunking
|-- embed_store.py         # Embedding and Chroma indexing pipeline
|-- query.py               # Retrieval and Ollama answer generation
|-- papers/                # Source academic PDFs
|-- chroma_db/             # Persistent Chroma database
|-- rag-env/               # Optional local Python virtual environment
`-- README.md
```

## Requirements

- Python 3.10 or newer
- Ollama
- At least 8 GB of RAM is recommended
- Internet access during initial package or model downloads
- Disk space for Python dependencies, embedding models, the Ollama model, PDFs, and the vector database

The project uses:

| Package | Purpose |
|---|---|
| `PyMuPDF` (`fitz`) | Extract text from PDF files |
| `sentence-transformers` | Generate embeddings with `all-MiniLM-L6-v2` |
| `chromadb` | Store and query vectors locally |
| `ollama` | Connect the Python application to Ollama |
| `streamlit` | Provide the web interface |

## Installation

Run the commands from the project root in Windows PowerShell.

### 1. Clone the repository

```powershell
git clone https://github.com/jliza009/RAG-ACADEMIA.git
cd RAG-ACADEMIA
```

### 2. Create and activate a virtual environment

```powershell
py -m venv rag-env
.\rag-env\Scripts\Activate.ps1
```

If PowerShell blocks activation, allow local scripts for the current process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\rag-env\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install PyMuPDF sentence-transformers chromadb ollama streamlit
```

### 4. Install Ollama and download the language model

Install Ollama for Windows, start Ollama, and pull the generation model:

```powershell
ollama pull llama3.1
```

Confirm Ollama is available:

```powershell
ollama list
```

`llama3.1` must be available locally because `query.py` explicitly uses that model name.

## Build the Vector Database

Place PDF files in `papers/`, then run:

```powershell
python embed_store.py
```

This pipeline:

- extracts text from every `.pdf` file in `papers/`
- creates 1,000-character chunks with a 200-character overlap
- generates embeddings for all chunks
- stores the collection in `chroma_db/`
- prints the number of embedded chunks and the collection count

On the first run, `embed_store.py` downloads `all-MiniLM-L6-v2`. It can take longer and use more memory when indexing a large corpus.

> If the collection already contains chunk IDs, rerunning `embed_store.py` may fail with duplicate IDs. In that case, remove only the `chroma_db/` directory and rebuild the index.

## Run the Application

Start the Streamlit interface:

```powershell
streamlit run app.py
```

Streamlit normally opens the application at `http://localhost:8501`.

Enter a question such as:

- What helps create an inclusive workplace?
- How can managers support neurodivergent employees?
- What barriers affect neurodivergent workers?
- Which workplace accommodations are commonly recommended?

The answer is generated only from the five most relevant chunks retrieved from Chroma. The **Sources used** panel shows the source PDF and a preview of each retrieved passage.

## Command-Line Usage

Run the built-in retrieval and generation example:

```powershell
python query.py
```

To ask another question in Python:

```python
from query import retrieve, generate_answer

question = "What workplace accommodations support neurodivergent employees?"
results = retrieve(question, n_results=5)
answer = generate_answer(question, results)

print(answer)
```

## Important Paths

All relative paths are resolved from the directory where each command is run. Run all commands from the project root.

| Path | Purpose |
|---|---|
| `papers/` | Input PDF corpus |
| `chroma_db/` | Persisted Chroma database |
| `query.py` | Retrieval and LLM generation functions |
| `app.py` | Streamlit user interface |

## Troubleshooting

### Ollama returns a connection or model error

Make sure the Ollama application or service is running, then verify that the model exists:

```powershell
ollama list
ollama pull llama3.1
```

### The query does not find papers

Build or rebuild the vector database:

```powershell
python embed_store.py
```

Confirm that:

- PDF files are inside `papers/`
- `chroma_db/` contains a collection named `research_papers`
- the app is run from the project root

### Duplicate collection or document IDs

The PDF filename and chunk number are used as Chroma IDs. Adding the same index to the collection twice can create duplicate-ID errors. Remove the existing `chroma_db/` directory and rerun `embed_store.py` if rebuilding from scratch.

### Sentence Transformer download is slow or blocked

The `all-MiniLM-L6-v2` model is downloaded on first use. Check internet connectivity and Hugging Face access, then retry. The model is reused from the local cache after successful download.

### Streamlit cannot import a package

Activate the virtual environment first:

```powershell
.\rag-env\Scripts\Activate.ps1
python -m pip install PyMuPDF sentence-transformers chromadb ollama streamlit
```

## Rebuilding the Index

After adding, removing, or changing PDFs, rebuild the index from the project root:

```powershell
Remove-Item -Recurse -Force .\chroma_db
python embed_store.py
```

This is the only way to remove documents that were previously indexed from the local corpus.

## Limitations

- Text extraction quality depends on whether each PDF contains accessible text. Scanned documents may require OCR.
- Chunking is character-based and is not section-aware.
- Retrieval is based on cosine-style semantic similarity rather than structured citation or full-document ranking.
- Answers can still be inaccurate if the retrieved passages are incomplete or weakly relevant.
- The project does not currently support indexing PDF updates incrementally.
- The prompt asks the LLM to avoid unsupported claims and cite retrieved source labels, but citation accuracy should still be checked manually.
- The included vector database and source PDFs may reflect the content present in this repository at the time of cloning.

## Research and Usage Disclaimer

This application is for research assistance and exploration. Retrieved passages and generated answers should not replace expert review, academic verification, institutional policy guidance, or professional advice.
