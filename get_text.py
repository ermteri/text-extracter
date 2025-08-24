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


def extract_text_and_fix_hyphens(pdf_path):
    """
    Extracts text from a PDF and re-joins hyphenated words.
    
    This function processes the document word-by-word, checking for hyphens
    at the end of lines and concatenating the words if they are split.
    """
    doc = fitz.open(pdf_path)
    fixed_words = []
    
    # Process pages to get a list of all words with their coordinates and block info
    all_words = []
    for page in doc:
        all_words.extend(page.get_text("words", sort=True)) # Use sort=True for better reading order

    # Iterate through the words to check for hyphenation across lines
    i = 0
    while i < len(all_words):
        word_info = all_words[i]
        word = word_info[4] # The word string is at index 4
        if ((word_info[5] == 0 and word_info[6] == 0) or
                (word_info[5] == 1 and word_info[6] == 0)):
            word = ""
        #if word == "244" or word == "10" or word == "20":
        #   print (word_info)
        # Check if the word ends with a hyphen and isn't a single character
        if word.endswith('-') and len(word) > 1 and i + 1 < len(all_words):
            next_word_info = all_words[i + 1]
            next_word = next_word_info[4]
            
            # Check if the next word is in the same text block (block_no)
            # and close in horizontal distance
            # This is a good heuristic to prevent merging words like "well-known"
            # across a line break
            # The "words" format is (x0, y0, x1, y1, 'word', block_no, line_no, word_no)
            if word_info[5] == next_word_info[5]:
                # Heuristically check if the next word is a continuation
                # This could be improved with more robust checks on coordinates
                # and line numbers.
                
                # Check if there is a small gap between the words and the next word is on the next line
                # A more robust check for a line break would be to compare line_no
                if word_info[6] != next_word_info[6]:
                    combined_word = word[:-1] + next_word
                    fixed_words.append(combined_word)
                    i += 2 # Skip the next word, as it has been combined
                    continue
        
        fixed_words.append(word)
        i += 1
        
    return " ".join(fixed_words)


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
        all_words = []
        for page in doc:
            # This returns a list of lists: [[word, x0, y0, x1, y1], ...]
            words_on_page = page.get_text("words", delimiters=None)
            all_words.extend(words_on_page)
        
        # Join the words from the list of lists into a single string.
        # The fourth element [4] of each sublist is the word itself.
        extracted_text = " ".join([word[4] for word in all_words if isinstance(word[4], str)])

        return extracted_text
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
        if len(sys.argv) > 2 and sys.argv[2] == 'h':
            text = extract_text_and_fix_hyphens(file_path)
        else:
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
