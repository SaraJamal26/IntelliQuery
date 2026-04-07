# Extract Text from PDF using pdfreader
from pdfreader import SimplePDFViewer
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import pdfplumber
import requests
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import os
from openai import AzureOpenAI

# Function to extract text from PDF
def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text


# Function to split text into sections of approximately 200 words
def split_text_into_sections(text, words_per_section=100):
    words = text.split()
    sections = []
    for i in range(0, len(words), words_per_section):
        section = " ".join(words[i:i + words_per_section])
        sections.append(section)
    return sections

# Save sections to file
def save_sections_to_file(sections, file_path):
    with open(file_path, 'w', encoding='utf-8') as f:
        for i, section in enumerate(sections):
            f.write(f"Section {i + 1}\n")
            f.write(section)
            f.write("&&&&&")

# Save text to file
def save_text_to_file(text, file_path):
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(text)

pdf_text = extract_text_from_pdf('Techlogix Employee Handbook.pdf')
save_text_to_file(pdf_text, 'pdf_text.txt')

# Split text into sections of 200 words
sections = split_text_into_sections(pdf_text, words_per_section=100)

# Save sections to a file
save_sections_to_file(sections, 'pdf_sections.txt')

model = SentenceTransformer('all-MiniLM-L6-v2')  # You can choose other models as well

# Convert paragraphs to vectors
paragraph_vectors = model.encode(sections)
import faiss
import numpy as np

# Create a FAISS index
dimension = paragraph_vectors.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(np.array(paragraph_vectors))

# Save FAISS index
faiss.write_index(index, 'faiss_index.index')