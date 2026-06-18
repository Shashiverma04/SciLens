import streamlit as st
from dotenv import load_dotenv
import os

from chunking import chunk_pages
from pdf_processor import extract_pages_from_pdf, extract_text_from_pdf
from embeddings import get_embeddings
from rag import RAG
from llm import generate_response, explain_figure
from image_extractor import extract_images
from metadata_extractor import extract_metadata

# 1. Page Config (Must be the first Streamlit command)
st.set_page_config(
    page_title="Research Paper Analyst",
    page_icon="logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()

st.markdown("""
    <style>
        .css-1544g2n, .st-emotion-cache-183lz37 { /* Target Streamlit's container */
            display: flex;
            align-items: center;
        }
        h1 {
            margin-top: 0px !important;
            padding-top: 0px !important;
        }
    </style>
""", unsafe_allow_html=True)

# 2. Use a tight column layout
col1, col2 = st.columns([1, 10])

with col1:
    st.image("logo.png", width=80)

with col2:
    st.markdown("<h1 style='margin-top: 5px;'>SciLens</h1>", unsafe_allow_html=True)

# --- SIDEBAR & NAVIGATION ---
with st.sidebar:
    import streamlit as st

with st.sidebar:
    col1, col2 = st.columns([2, 5])
    
    with col1:
        st.image('icon.png', width=50) 
        
    with col2:
        st.markdown("<h1 style='margin-top: -10px;'>Operations</h1>", unsafe_allow_html=True)
    
    st.divider()
    if "current_file" in st.session_state:
        st.success(f"✅ Active: {st.session_state['current_file']}")

        if st.button("🔄 Upload New Paper", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    else:

        uploaded_file = st.file_uploader(
            "Upload Research Paper",
            type=["pdf"]
        )

        if uploaded_file:

            st.session_state["current_file"] = (
                uploaded_file.name
            )

            st.session_state["uploaded_file"] = (
                uploaded_file
            )

            st.rerun()

    st.divider()

    if "page" not in st.session_state:
        st.session_state.page = "Dashboard"

    page = st.radio(
        "Navigation",
        ["Dashboard", "Summary", "Chat", "Figures"],
        key="page",
        format_func=lambda x: {
            "Dashboard": "📊 Dashboard",
            "Summary": "📝 Summary",
            "Chat": "💬 Chat",
            "Figures": "📈 Figures"
        }.get(x, x)
    )

# --- STATE INITIALIZATION ---
if "messages" not in st.session_state:
    st.session_state["messages"] = []

uploaded_file = st.session_state.get(
    "uploaded_file",
    uploaded_file if "uploaded_file" in locals() else None
)

# --- EMPTY STATE (NO FILE) ---
if not uploaded_file:
    st.markdown("### Welcome to your AI Research Assistant")
    st.info("👈 Please upload a PDF document in the sidebar to get started.")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("**📝 Generate Summaries**\nQuickly grasp core concepts.")
    with col2:
        st.markdown("**💬 Ask Questions**\nChat directly with the paper.")
    with col3:
        st.markdown("**📈 Explain Figures**\nAnalyze complex charts and graphs.")
    with col4:
        st.markdown("**📊 Explore Insights**\nDeep dive into methodologies.")

# --- PROCESSING UPLOADED FILE ---
if uploaded_file:
    current_file = uploaded_file.name

    if "rag" not in st.session_state or st.session_state.get("current_file") != current_file:
        with st.status("Processing PDF Document...", expanded=True) as status:
            os.makedirs("uploads", exist_ok=True)
            pdf_path = f"uploads/{uploaded_file.name}"

            st.write("Saving file...")
            with open(pdf_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            st.write("Extracting pages and chunks...")
            pages = extract_pages_from_pdf(pdf_path)
            chunks = chunk_pages(pages)
            paper_text = "\n".join(chunk["text"] for chunk in chunks)

            st.write("Extracting images...")
            images = extract_images(pdf_path)
            st.session_state["images"] = images

            st.write("Building vector database...")
            embeddings = get_embeddings([chunk["text"] for chunk in chunks])
            rag = RAG()
            rag.build_index(chunks, embeddings)

            # Save to session state
            st.session_state["rag"] = rag
            st.session_state["current_file"] = current_file
            st.session_state["uploaded_file"] = uploaded_file
            st.session_state["pages"] = pages
            st.session_state["chunks"] = chunks
            
            status.update(label="Processing Complete!", state="complete", expanded=False)

    # Retrieve processed variables from session state
    pages = st.session_state.get("pages", [])
    chunks = st.session_state.get("chunks", [])
    paper_text = "\n".join(chunk["text"] for chunk in chunks) if chunks else ""

    # --- PAGES ---
    
    # 1. DASHBOARD
    if page == "Dashboard":
        st.header("Paper Overview")
        st.markdown(f"**Filename:** `{uploaded_file.name}`")
        st.divider()

        st.subheader("📊 Analytics")
        stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
        
        with stats_col1:
            st.metric("Total Pages", len(pages))
        with stats_col2:
            st.metric("Text Chunks", len(chunks))
        with stats_col3:
            st.metric("Figures Found", len(st.session_state.get("images", [])))
        with stats_col4:
            st.metric("Questions Asked", len(st.session_state["messages"]) // 2)

    # 2. SUMMARY
    elif page == "Summary":
        st.header("📝 Paper Summary")
        
        if st.button("Generate Comprehensive Summary", type="primary"):
            with st.spinner("Analyzing document structure and generating summary..."):
                final_prompt = f"""
                Create a complete research paper summary.

                Include:
                1. Short Summary
                2. Problem Statement
                3. Methodology
                4. Results
                5. Conclusion
                6. Future Work

                Research Paper:
                {paper_text[:50000]}
                """
                final_summary = generate_response(final_prompt)
                st.session_state["summary"] = final_summary

        if "summary" in st.session_state:
            st.divider()
            st.markdown(st.session_state["summary"])

    # 3. CHAT
    elif page == "Chat":
        st.header("💬 Chat with Paper")
        
        # Display chat history
        for message in st.session_state["messages"]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat Input
        question = st.chat_input("Ask a question about the methodology, results, etc...")

        if question:
            # 1. Save and display user message
            st.session_state["messages"].append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            # 2. Retrieve relevant chunks
            query_embedding = get_embeddings([question])
            relevant_chunks = st.session_state["rag"].search(query_embedding, top_k=3)

            # 4. Generate Answer
            context = "\n\n".join([f"[Page {chunk['page']}]\n{chunk['text']}" for chunk in relevant_chunks])
            prompt = f"""
            You are a research paper assistant.
            Answer using ONLY the provided context.
            If the context contains enough information, answer clearly.
            If the context contains partial information, provide the best answer possible.
            Only reply with 'Not found in paper.' when the context contains no relevant information.

            Context:
            {context}

            Question:
            {question}
            """
            
            with st.spinner("Thinking..."):
                answer = generate_response(prompt)

            # 5. Save and display assistant response
            with st.chat_message("assistant"):
                st.markdown(answer)
                
                # Show sources if answer was found
                if answer.strip() != "Not found in paper.":
                    source_pages = sorted(set(chunk["page"] for chunk in relevant_chunks))
                    st.caption(f"Sources: " + ", ".join(f"Page {p}" for p in source_pages))

            st.session_state["messages"].append({"role": "assistant", "content": answer})

    # 4. FIGURES
    elif page == "Figures":
        st.header("📈 Extracted Figures")
        
        if "images" in st.session_state and st.session_state["images"]:
            st.write(f"Found **{len(st.session_state['images'])}** figures in the document.")
            st.divider()

            for idx, image_data in enumerate(st.session_state["images"]):
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.image(image_data["path"], use_container_width=True)
                    st.caption(f"Located on Page {image_data['page']}")
                
                with col2:
                    explanation_key = f"figure_{idx}"
                    if st.button(f"Analyze Figure {idx+1}", key=f"btn_{idx}"):
                        with st.spinner("Analyzing visual data..."):
                            if explanation_key not in st.session_state:
                                explanation = explain_figure(image_data["path"])
                                st.session_state[explanation_key] = explanation
                    
                    if explanation_key in st.session_state:
                        st.info(st.session_state[explanation_key])
                        
                st.divider()
        else:
            st.info("No figures or images were detected in this document.")