import docx
import PyPDF2
import os
import logging
from pathlib import Path
from typing import List, Optional
import re

def read_pdf_file(file_path: str):
    text = ""
    with open(file_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text() + '\n'
    return text

def read_docx_file(file_path: str):
    doc = docx.Document(file_path)
    return "\n".join([paragraph.text for paragraph in doc.paragraphs])


def read_document(file_path: str):
    _, file_extension = os.path.splitext(file_path)
    file_extension = file_extension.lower()

    if file_extension == '.pdf':
        return read_pdf_file(file_path)
    elif file_extension == '.docx':
        return read_docx_file(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_extension}")
    
def split_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Split text into chunks with improved sentence handling and optional overlap
    
    Args:
        text: Input text to split
        chunk_size: Target size for each chunk
        overlap: Number of characters to overlap between chunks
    """
    if not text or not text.strip():
        return []
    
    # Clean and normalize text
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Split into sentences using regex for better sentence detection
    sentence_pattern = r'(?<=[.!?])\s+'
    sentences = re.split(sentence_pattern, text)
    
    chunks = []
    current_chunk = []
    current_size = 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        
        # Ensure proper sentence ending
        if not re.search(r'[.!?]$', sentence):
            sentence += '.'

        sentence_size = len(sentence)

        # If single sentence is larger than chunk_size, split it further
        if sentence_size > chunk_size:
            # Split long sentences by commas or other punctuation
            sub_parts = re.split(r"(?<=[,;:])\s+", sentence)
            for part in sub_parts:
                part = part.strip()
                if part:
                    chunks.append(part)
            continue

        # Check if adding this sentence would exceed chunk size
        if current_size + sentence_size > chunk_size and current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append(chunk_text)
            
            # Handle overlap
            if overlap > 0 and chunks:
                overlap_text = chunk_text[-overlap:] if len(chunk_text) > overlap else chunk_text
                current_chunk = [overlap_text, sentence]
                current_size = len(overlap_text) + sentence_size
            else:
                current_chunk = [sentence]
                current_size = sentence_size
        else:
            current_chunk.append(sentence)
            current_size += sentence_size + 1  # +1 for space

    # Add the last chunk if it exists
    if current_chunk:
        chunks.append(' '.join(current_chunk))

    # Filter out very small chunks (less than 10% of target size)
    min_chunk_size = max(10, chunk_size // 10)
    filtered_chunks = [chunk for chunk in chunks if len(chunk) >= min_chunk_size]
    
    logging.info(f"Split text into {len(filtered_chunks)} chunks")
    return filtered_chunks