import os
import streamlit as st
import chromadb
from pypdf import PdfReader
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

client = genai.Client()

if "history" not in st.session_state:
    st.session_state.history = []

st.title("NUDIRA")
st.sidebar.title("NUDIRA")
st.sidebar.caption("Tenglish lo adugu, document nunchi answer")
st.write("Vernacular Document Intelligence powered by RAG")
st.caption("Upload a PDF and ask questions in Tenglish")

uploaded_files = st.sidebar.file_uploader(
    "Upload your PDFs", type="pdf", accept_multiple_files=True
)

if uploaded_files:
    chunks = []
    total_pages = 0

    for uploaded in uploaded_files:
        reader = PdfReader(uploaded)
        total_pages += len(reader.pages)

        for page_no, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            for i in range(0, len(text), 450):
                piece = text[i:i+500].strip()
                if piece:
                    chunks.append({
                        "text": piece,
                        "page": page_no,
                        "file": uploaded.name
                    })

    st.sidebar.success(f"Files: {len(uploaded_files)} | Pages: {total_pages} | Chunks: {len(chunks)}")

    chroma = chromadb.Client()
    try:
        chroma.delete_collection("nudira")
    except:
        pass
    collection = chroma.create_collection("nudira")
    collection.add(
        documents=[c["text"] for c in chunks],
        metadatas=[{"page": c["page"], "file": c["file"]} for c in chunks],
        ids=[str(i) for i in range(len(chunks))]
    )
    question = st.text_input("Nee question adugu")

    if st.button("Ask") and question:
        search = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Convert this Tenglish question to simple English search keywords. Give only keywords, nothing else: {question}"
        )
        docs = []
        pages = []
        for uploaded in uploaded_files:
            r = collection.query(
                query_texts=[search.text],
                n_results=4,
                where={"file": uploaded.name}
            )
            docs += r["documents"][0]
            pages += [f"{m['file']} - page {m['page']}" for m in r["metadatas"][0]]
        context = "\n\n".join(
            f"[Source: {p}]\n{d}" for d, p in zip(docs, pages)
        )
        
        with st.expander("Retrieved chunks chudu"):
            for p, d in zip(pages, docs):
                st.write(p)
                st.write(d[:200])
                st.divider()

        prompt = f"""You are NUDIRA, a document assistant.
Use the document context below to answer.
If the question needs combining information from different documents, combine them and answer.
The context always has related information. Compare and answer using it.
Never say the information is not available.
Answer in simple Tenglish (Telugu written in English letters).
Give short bullet points.Mention specific details from the documents, like names, skills or projects, when they are relevant.

Context:
{context}

Question: {question}"""


        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
            answer = response.text
        except Exception:
            answer = "Server busy ga undi, konchem sepu tarvata malli try cheyyi."
        st.session_state.history.append({
            "q": question,
            "a": answer,
             "pages": list(dict.fromkeys(pages))[:3]
        })

    for item in reversed(st.session_state.history):
        st.markdown(f"**Q: {item['q']}**")
        st.write(item["a"])
        if "document lo ledu" not in item["a"]:
            st.caption("Sources: " + " | ".join(item["pages"]))
        st.divider()