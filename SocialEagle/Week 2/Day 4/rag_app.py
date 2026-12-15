import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()  # reads SocialEagle/.env so OPENAI_API_KEY is set

# Chunk settings. Splitting happens page by page, so a chunk never crosses a page
# boundary and its page number is always correct.
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

# How many chunks to pull from EACH uploaded file for every question.
CHUNKS_PER_FILE = 3

INSTRUCTIONS = (
    "Answer the question using ONLY the excerpts above. Cite file and page for every claim, "
    "like (handbook.pdf, p. 7). If excerpts give different values for the same thing, state "
    "each value with its citation. If the excerpts do not contain the answer, say: "
    "Not found in the documents."
)

CONFLICT_CHECK = (
    "Below are excerpts from one or more documents, each labelled with its file and page.\n"
    "Your only job: decide whether any two excerpts give DIFFERENT values, numbers or rules "
    "for the same thing. Ignore whether they answer the question.\n"
    "Reply in exactly this format:\n"
    "CONFLICT: YES or NO\n"
    "If YES, one line: claim A (file, p. N) vs claim B (file, p. N)."
)

splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)


def load_and_split(uploaded_file):
    """Save one uploaded PDF to a temp file, load it page by page, and split it into chunks."""
    suffix = Path(uploaded_file.name).suffix or ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getbuffer())
        tmp_path = tmp.name
    try:
        pages = PyPDFLoader(tmp_path).load()
    finally:
        os.remove(tmp_path)

    for page in pages:
        # PyPDFLoader stores the temp path as 'source' and a 0-based 'page'.
        # Replace them with the real file name and a 1-based page number.
        page.metadata["source"] = uploaded_file.name
        page.metadata["page"] = page.metadata.get("page", 0) + 1

    return splitter.split_documents(pages)


def retrieve(question):
    """Get the best chunks from every uploaded file, not just the overall best matches."""
    store = st.session_state.store
    docs = []
    for file_name in st.session_state.files:
        docs.extend(
            store.similarity_search(question, k=CHUNKS_PER_FILE, filter={"source": file_name})
        )
    return docs


def build_prompt(excerpts, question):
    return f"Excerpts:\n{excerpts}\n\nQuestion: {question}\n\n{INSTRUCTIONS}"


def find_conflicts(excerpts, question, llm):
    prompt = f"Question: {question}\n\nExcerpts:\n{excerpts}\n\n{CONFLICT_CHECK}"
    return llm.invoke(prompt).content


st.set_page_config(page_title="Multi-PDF RAG", page_icon="📚")
st.title("Multi-PDF RAG with Sources")

api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    st.error("OPENAI_API_KEY is not set. Set it in your environment, then restart the app.")
    st.stop()

files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)

if files and "store" not in st.session_state:
    with st.spinner("Chunking and embedding your PDFs..."):
        all_chunks = []
        for f in files:
            all_chunks.extend(load_and_split(f))
        st.session_state.store = FAISS.from_documents(all_chunks, OpenAIEmbeddings())
        st.session_state.files = [f.name for f in files]
        st.session_state.chunk_count = len(all_chunks)

if "store" in st.session_state:
    st.success(
        f"Uploaded: {', '.join(st.session_state.files)}\n\n"
        f"Indexed {st.session_state.chunk_count} chunks."
    )

    question = st.text_input("Ask a question across all uploaded PDFs")

    if question:
        with st.spinner("Searching and answering..."):
            docs = retrieve(question)
            excerpts = "\n\n".join(
                f"[{d.metadata['source']}, p. {d.metadata['page']}]\n{d.page_content}"
                for d in docs
            )
            llm = ChatOpenAI(model="gpt-4o", temperature=0)
            conflict_report = find_conflicts(excerpts, question, llm)
            answer = llm.invoke(build_prompt(excerpts, question)).content

        st.markdown(f"**Q: {question}**")
        st.markdown(f"**A:** {answer}")

        if "CONFLICT: YES" in conflict_report.upper():
            st.warning(conflict_report)
        else:
            st.info("No conflicts found between the retrieved excerpts.")

        # Show only the pages the answer actually cites
        sources = sorted({(d.metadata["source"], d.metadata["page"]) for d in docs})
        cited = [(name, page) for name, page in sources if f"{name}, p. {page}" in answer]
        st.caption("Sources: " + " | ".join(f"{name} - page {page}" for name, page in cited))

        with st.expander("Retrieved excerpts"):
            for d in docs:
                st.markdown(f"**{d.metadata['source']} - page {d.metadata['page']}**")
                st.text(d.page_content)