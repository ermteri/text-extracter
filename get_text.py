import sys
import os
import fitz  # PyMuPDF
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
import nltk
nltk.download('punkt')

def split_into_sentences(text):
    """Splits a string of text into a list of sentences."""
    return nltk.sent_tokenize(text)

def extract_text_from_epub(epub_path):
    """Extracts and returns text from an EPUB file."""
    try:
        book = epub.read_epub(epub_path)
        text = ''
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                soup = BeautifulSoup(item.content, 'html.parser')
                text += soup.get_text() + ' '
        return text.strip()
    except Exception as e:
        return f"Error extracting text from EPUB: {e}"

def extract_text_from_pdf(pdf_path):
    """Extracts and returns text from a PDF file."""
    try:
        doc = fitz.open(pdf_path)
        text = ''
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        return f"Error extracting text from PDF: {e}"

def main():
    """Main function to handle file input and call the correct extractor."""
    if len(sys.argv) < 2:
        print("Usage: python get_text.py <file_path.epub/pdf>")
        sys.exit(1)

    file_path = sys.argv[1]
    if not os.path.exists(file_path):
        print(f"Error: The file '{file_path}' was not found.")
        sys.exit(1)

    file_extension = os.path.splitext(file_path)[1].lower()
    text = None

    if file_extension == '.epub':
        text = extract_text_from_epub(file_path)
    elif file_extension == '.pdf':
        text = extract_text_from_pdf(file_path)
    else:
        print("Error: Unsupported file type. Please provide a .epub or .pdf file.")
        sys.exit(1)

    if text and "Error" not in text:
        # Split the text into sentences
        sentences = split_into_sentences(text)
        for sentence in sentences:
            if sentence.strip():  # Avoid printing empty lines
                print(sentence.strip())
    else:
        print(text)

if __name__ == "__main__":
    main()