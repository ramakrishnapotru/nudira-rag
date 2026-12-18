# NUDIRA
Vernacular Document Intelligence powered by RAG

Upload PDFs and ask questions in Tenglish (Telugu written in English letters).
Answers come only from your documents, with source file and page citations.

## How it works
1. PDF text is extracted with pypdf
2. Text is split into 500-character chunks with overlap
3. Chunks are stored in ChromaDB with file and page metadata
4. Tenglish question is converted to English search keywords using Gemini
5. Relevant chunks are retrieved from every uploaded file
6. Gemini answers in simple Tenglish using only the retrieved context

## Run
pip install -r requirements.txt
streamlit run app.py

Create a .env file with GEMINI_API_KEY=your_key