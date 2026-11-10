import fitz #this is the import name for PyMuPDF

def extract_text(pdf_path):
    """
    Takes the file path to a pdf and returns the text content of the pdf as a long string.
    """

    doc = fitz.open(pdf_path)  # open the PDF file
    text = "" # initialize an empty string to hold the text content

    for page in doc:  # iterate over each page in the PDF one at a time
        text += page.get_text()  # extract the text from the page and append it to the text string (adds on to what we have)

    return text  # return the full text content of the PDF as a single string

sample_text = extract_text("papers/Economical Accommodations for Neurodivergent Students in Software.pdf")  # call the function with the path to your PDF file
print(sample_text[:1000])  # print the extracted text to the console

import os 

def extract_all_papers(folder_path):
    """
    Takes the path to a folder and extracts the text content from all PDF files in that folder.
    Returns a dictionary where the keys are the file names and the values are the extracted text content.
    """

    all_texts = {}  # initialize an empty dictionary to hold the extracted text content

    for filename in os.listdir(folder_path):  # list each file in the folder
        if filename.endswith(".pdf"):  # check if the file is a PDF
            full_path = os.path.join(folder_path, filename)  # create the full path to the PDF file
            print(f"Extracting:{filename}") # print the name of the file being processed
            all_texts[filename] = extract_text(full_path)  # call the extract_text function and store the result in the dictionary    
            
    return all_texts  # return the dictionary containing all extracted text content

# Running it
papers = extract_all_papers("papers")  # call the function with the path to your folder containing PDF files
print(f"Extracted {len(papers)} papers.")  # print the number of papers extracted

#-----Chunk the Text-----

def chunk_text(text, chunk_size=1000, overlap=200):
    """
    Takes a long string of text and splits it into smaller chunks of a specified size with a specified overlap.
    chunk_size = how many characters per chunk
    overlap = how many characters repeat between consecutive chunks
    Returns a list of text chunks.
    """

    chunks = []  # initialize an empty list to hold the text chunks
    start = 0  # initialize the starting index for the first chunk

    while start < len(text):  # continue until we reach the end of the text
        end = start + chunk_size  # calculate the ending index for the current chunk
        chunk = text[start:end]  # extract the chunk from the text
        chunks.append(chunk)  # add the chunk to the list of chunks
        start += chunk_size - overlap  # move the starting index forward by chunk_size minus overlap
                                       # stepping back by overlap so chunks share some tex

    return chunks  # return the list of text chunks

def chunk_all_papers(papers_dict):
    """
    Takes the {filename: text} dictionary and returns a list of chunks,
    where each chunk knows which paper it came from.
    """

    all_chunks = []  # initialize an empty list to hold all chunks

    for filename, text in papers_dict.items():  # iterate over each paper in the dictionary
        chunks = chunk_text(text)  # call the chunk_text function to split the text into chunks
        for i, chunk in enumerate(chunks):  # iterate over each chunk, i = index number
            all_chunks.append({
                "text": chunk,  # the text of the chunk
                "source": filename,  # the name of the paper the chunk came from
                "chunk_id": f"{filename}_{i}"  # a unique identifier for the chunk
            })
    return all_chunks

all_chunks = chunk_all_papers(papers)  # call the function to chunk all papers
print(f"Created {len(all_chunks)} chunks from {len(papers)} papers")  # print the number of chunks created
print(all_chunks[0])  # print the first chunk to see what it looks like