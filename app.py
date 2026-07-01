import os
import streamlit as st
from pathlib import Path
from src.search import RagSearch
from src.data_loader import load_all_documents

# Set page configurations
st.set_page_config(
    page_title="RAG Document Chat Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium styling
st.markdown("""
<style>
    /* Dark-mode first sleek appearance */
    .stApp {
        background-color: #0e1117;
        color: #e0e6ed;
    }
    
    /* Title gradient */
    .main-title {
        font-family: 'Inter', sans-serif;
        font-size: 2.8rem;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        text-align: center;
        font-size: 1.1rem;
        color: #8892b0;
        margin-bottom: 2rem;
    }
    
    /* Glassmorphism sidebar */
    section[data-testid="stSidebar"] {
        background-color: #171923;
        border-right: 1px solid #2d3748;
    }
    
    /* Source Cards styling */
    .source-card {
        background-color: #1a202c;
        border: 1px solid #2d3748;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
    }
    
    .source-header {
        font-weight: bold;
        color: #63b3ed;
        font-size: 0.9rem;
        display: flex;
        justify-content: space-between;
        margin-bottom: 6px;
    }
    
    .source-meta {
        font-size: 0.8rem;
        color: #a0aec0;
    }
    
    .source-body {
        font-size: 0.85rem;
        color: #cbd5e0;
        background-color: #2d3748;
        padding: 8px;
        border-radius: 4px;
        margin-top: 6px;
        max-height: 150px;
        overflow-y: auto;
        white-space: pre-wrap;
    }
    
    /* Quick prompt button styling */
    .stButton>button {
        background-color: #1e293b;
        color: #cbd5e0;
        border: 1px solid #334155;
        border-radius: 20px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        border-color: #63b3ed;
        color: #63b3ed;
        background-color: #0f172a;
    }
</style>
""", unsafe_allow_html=True)

# Initialize RAG Search
@st.cache_resource
def get_rag_search():
    try:
        return RagSearch()
    except Exception as e:
        st.error(f"Error initializing RAG Search: {e}")
        return None

rag_search = get_rag_search()

# Sidebar Setup
st.sidebar.markdown("<h2 style='text-align: center; color: #63b3ed;'>⚙️ Configuration</h2>", unsafe_allow_html=True)

# LLM Selection
llm_options = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-specdec",
    "llama3-70b-8192",
    "llama3-8b-8192",
    "mixtral-8x7b-32768"
]
selected_llm = st.sidebar.selectbox("LLM Model", options=llm_options, index=0)

# Update model in backend dynamically
if rag_search:
    rag_search.update_model(selected_llm)

# Top K parameter
top_k = st.sidebar.slider("Retrieved Documents Limit (Top-K)", min_value=1, max_value=10, value=3)

# Database Stats & Directory scanner
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Knowledge Base Stats")

def get_kb_files():
    data_path = Path("data")
    if data_path.exists():
        files = []
        for ext in ["**/*.pdf", "**/*.txt", "**/*.csv", "**/*.docx"]:
            files.extend(list(data_path.glob(ext)))
        return files
    return []

kb_files = get_kb_files()
st.sidebar.markdown(f"**Loaded Files:** {len(kb_files)}")
for file in kb_files[:5]:
    st.sidebar.markdown(f"- `{file.name}`")
if len(kb_files) > 5:
    st.sidebar.markdown(f"- *and {len(kb_files)-5} more...*")

# Database Rebuilding
st.sidebar.markdown("---")
st.sidebar.markdown("### 🔄 Index Management")
if st.sidebar.button("Rebuild FAISS Vector Index"):
    with st.spinner("Scanning data/ and rebuilding vector index..."):
        try:
            docs = load_all_documents("data")
            if docs:
                if rag_search:
                    rag_search.vectorstore.build_from_documents(docs)
                    st.sidebar.success("Successfully rebuilt index!")
                    st.cache_resource.clear()
                    st.rerun()
                else:
                    st.sidebar.error("RAG search not initialized.")
            else:
                st.sidebar.warning("No documents found in 'data/' to index.")
        except Exception as e:
            st.sidebar.error(f"Rebuild failed: {e}")

# Title of the application
st.markdown("<div class='main-title'>🧠 RAG Document Assistant</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Interact with your documents using advanced FAISS Retrieval & Groq LLM</div>", unsafe_allow_html=True)

# Conversation State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show clickable helper prompt suggestions
st.markdown("### 💡 Try asking:")
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("What is trixn primary sensor in trixn project?", key="q1"):
        st.session_state.current_query = "What is trixn primary sensor used in trixn project?"
with col2:
    if st.button("What is the attention mechanism?", key="q2"):
        st.session_state.current_query = "what is attention mechanism?"
with col3:
    if st.button("What are basic Python concepts?", key="q3"):
        st.session_state.current_query = "What is python language introduction?"

# Determine active prompt (from search input or clicked buttons)
active_query = None
if "current_query" in st.session_state and st.session_state.current_query:
    active_query = st.session_state.current_query
    st.session_state.current_query = None  # Reset for next actions

# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
        # Display sources if assistant message had them
        if msg["role"] == "assistant" and "sources" in msg and msg["sources"]:
            with st.expander("🔍 Retained Source Chunks", expanded=False):
                for i, src in enumerate(msg["sources"]):
                    meta = src.get("metadata", {})
                    source_path = meta.get("source", "Unknown Document")
                    # Clean absolute path or long paths for readable output
                    filename = Path(source_path).name
                    distance = src.get("distance", 0.0)
                    content = meta.get("text", "No snippet available.")
                    page_num = meta.get("page", None)
                    page_str = f" | Page {page_num+1}" if page_num is not None else ""
                    
                    st.markdown(f"""
                    <div class='source-card'>
                        <div class='source-header'>
                            <span>📄 {filename}{page_str}</span>
                            <span class='source-meta'>Distance: {distance:.4f}</span>
                        </div>
                        <div class='source-body'>{content}</div>
                    </div>
                    """, unsafe_allow_html=True)

# Input box for new queries
user_input = st.chat_input("Enter your query here...")
if user_input:
    active_query = user_input

# Handle query execution
if active_query:
    # Render user query message instantly
    st.session_state.messages.append({"role": "user", "content": active_query})
    with st.chat_message("user"):
        st.markdown(active_query)
        
    # Render assistant response with spinner
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Querying local vector store & generating summary..."):
            if rag_search:
                summary, sources = rag_search.search_with_sources(active_query, top_k=top_k)
            else:
                summary, sources = "RAG assistant backend is offline.", []
                
            response_placeholder.markdown(summary)
            
            # Show sources
            if sources:
                with st.expander("🔍 Retained Source Chunks", expanded=False):
                    for i, src in enumerate(sources):
                        meta = src.get("metadata", {})
                        source_path = meta.get("source", "Unknown Document")
                        filename = Path(source_path).name
                        distance = src.get("distance", 0.0)
                        content = meta.get("text", "No snippet available.")
                        page_num = meta.get("page", None)
                        page_str = f" | Page {page_num+1}" if page_num is not None else ""
                        
                        st.markdown(f"""
                        <div class='source-card'>
                            <div class='source-header'>
                                <span>📄 {filename}{page_str}</span>
                                <span class='source-meta'>Distance: {distance:.4f}</span>
                            </div>
                            <div class='source-body'>{content}</div>
                        </div>
                        """, unsafe_allow_html=True)
            
        # Append message and source list to session state history
        st.session_state.messages.append({
            "role": "assistant",
            "content": summary,
            "sources": sources
        })
        
        # Trigger page update to preserve state cleanly
        st.rerun()