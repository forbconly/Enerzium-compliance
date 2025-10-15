# enerzium_compliance_checker.py
"""
Enerzium - Compliance Checker
- Clean, minimal UI with centered layout
- Dual-mode:
    1. KB Query (no file) → answers using KB only
    2. Submission Check (file uploaded) → clause-level audit
- Enhanced styling and user experience
- Environment variables: OPENAI_API_KEY, ASSISTANT_ID
"""

from dotenv import load_dotenv
load_dotenv()

import os, time, hashlib
from io import BytesIO
import streamlit as st
from pypdf import PdfReader
from docx import Document
from openai import OpenAI

# --- Config ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ASSISTANT_ID = os.getenv("ASSISTANT_ID")

if not OPENAI_API_KEY or not ASSISTANT_ID:
    st.warning("⚠️ Set OPENAI_API_KEY and ASSISTANT_ID in .env or environment variables.")
    st.stop()

client = OpenAI(api_key=OPENAI_API_KEY)

# --- Custom CSS for centered layout and improved styling ---
st.markdown("""
<style>
    /* Center main content */
    .block-container {
        max-width: 1000px;
        padding-top: 2rem;
    }
    
    /* Center title and subtitle */
    h1 {
        text-align: center;
        color: #1f77b4;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Style file uploader */
    [data-testid="stFileUploader"] {
        background-color: #f8f9fa;
        border: 2px dashed #1f77b4;
        border-radius: 10px;
        padding: 1.5rem;
        text-align: center;
    }
    
    [data-testid="stFileUploader"] label {
        font-weight: 600;
        color: #1f77b4;
    }
    
    /* Style buttons */
    .stButton > button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: 600;
        border-radius: 8px;
        padding: 0.75rem;
        border: none;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background-color: #155a8a;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    /* Mode badge styling */
    .mode-badge {
        text-align: center;
        padding: 0.5rem;
        border-radius: 8px;
        font-weight: 600;
        margin: 1rem 0;
    }
    
    .mode-kb {
        background-color: #e3f2fd;
        color: #1976d2;
    }
    
    .mode-audit {
        background-color: #fff3e0;
        color: #f57c00;
    }
    
    /* Info boxes */
    .stAlert {
        border-radius: 8px;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: #f8f9fa;
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# --- Streamlit UI ---
st.set_page_config(
    page_title="Enerzium - Compliance Checker",
    page_icon="🔍",
    layout="centered"
)

st.title("Enerzium AI - Compliance Checker")
st.markdown('<p class="subtitle">Ask the Knowledge Base or upload a Submission Document for a clause-level audit</p>', unsafe_allow_html=True)

# Input section
user_query = st.text_area(
    "📝 Enter your query or instructions",
    placeholder="Ask about compliance requirements, or provide audit instructions...",
    height=140,
    help="Enter your question for KB query mode, or audit instructions for submission check mode"
)

# File upload with better styling
uploaded_file = st.file_uploader(
    "📎 Upload Submission Document (optional)",
    type=["pdf", "txt", "doc", "docx"],
    help="Upload a PDF, TXT, DOC, or DOCX file to run a compliance audit"
)

# Determine and display mode
mode = "Submission Check" if uploaded_file else "KB Query"
mode_class = "mode-audit" if uploaded_file else "mode-kb"
mode_icon = "📋" if uploaded_file else "💡"

st.markdown(f'<div class="mode-badge {mode_class}">{mode_icon} Mode: {mode}</div>', unsafe_allow_html=True)

# Run button
run_button = st.button("🚀 Run Analysis", use_container_width=True)

# --- Helpers ---
def sha256_of_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def extract_text_from_pdf_bytes(b: bytes) -> str:
    """Extract text from PDF with error handling"""
    try:
        # Wrap bytes in BytesIO to provide file-like interface
        pdf_file = BytesIO(b)
        reader = PdfReader(pdf_file)
        texts = [p.extract_text() or "" for p in reader.pages]
        return "\n\n".join(texts)
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return ""

def extract_text_from_txt_bytes(b: bytes) -> str:
    """Extract text from TXT file with error handling"""
    try:
        return b.decode("utf-8", errors="ignore")
    except Exception as e:
        st.error(f"Error reading TXT file: {e}")
        return ""

def extract_text_from_docx_bytes(b: bytes) -> str:
    """Extract text from DOCX file with error handling"""
    try:
        docx_file = BytesIO(b)
        doc = Document(docx_file)
        texts = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
        return "\n\n".join(texts)
    except Exception as e:
        st.error(f"Error reading DOCX file: {e}")
        return ""

# --- Prompt templates ---
KB_QUERY_PROMPT = """
You are ComplianceGPT, an audit-grade compliance assistant.
Answer user questions using only the Knowledge Base (KB) already uploaded to this Assistant.
Cite clauses, standards, or regulations wherever relevant.
If you cannot find direct references, clearly state that the KB does not provide explicit guidance.
Keep answers concise and professional.
"""

AUDIT_PROMPT_HEADER = """
You are ComplianceGPT, an audit-grade compliance assistant.
Perform a clause-level compliance check between the uploaded Submission Document and the Knowledge Base (KB) already attached to this Assistant.

Follow the v1.0 audit-grade instruction set:
- Provide clause-level table: Standard Name, Clause/Section, Summary, Compliance Status, Evidence from Submission Document, Notes
- Include severity (Critical / Major / Minor) if gaps are found
- Provide confidence score / level
- Provide an Executive Summary
- Reference KB clauses precisely
- Keep output structured and readable
"""

# --- OpenAI Assistant helpers ---
def create_thread_and_run(client, assistant_id: str, user_message: str, file_meta: dict=None):
    """Create a thread and run with the assistant"""
    thread = client.beta.threads.create()
    thread_id = thread.id

    content = user_message
    if file_meta:
        content = f"[FILE_META] filename: {file_meta['filename']}, checksum: {file_meta['checksum']}\n\n" + content

    client.beta.threads.messages.create(thread_id=thread_id, role="user", content=content)
    run = client.beta.threads.runs.create(thread_id=thread_id, assistant_id=assistant_id)
    
    return thread_id, run.id

def poll_run_until_complete(client, thread_id: str, run_id: str, poll_interval_s=2, timeout_s=300):
    """Poll the run until it completes with progress indicator"""
    t0 = time.time()
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    while True:
        elapsed = time.time() - t0
        progress = min(elapsed / timeout_s, 0.99)
        progress_bar.progress(progress)
        
        run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run_id)
        status_text.text(f"Status: {run.status.upper()} | Elapsed: {int(elapsed)}s")
        
        if run.status == "completed":
            progress_bar.progress(1.0)
            status_text.empty()
            progress_bar.empty()
            return run
        if run.status in ("failed", "cancelled", "expired"):
            progress_bar.empty()
            status_text.empty()
            return run
        if elapsed > timeout_s:
            progress_bar.empty()
            status_text.empty()
            st.warning("⏱️ Polling timed out. The run may still complete. Check back using the run_id.")
            return run
        
        time.sleep(poll_interval_s)

def fetch_thread_messages(client, thread_id: str):
    """Fetch all messages from a thread"""
    msgs = client.beta.threads.messages.list(thread_id=thread_id)
    return msgs.data

def extract_assistant_text(messages):
    """Extract clean text from assistant messages"""
    output_text = ""
    for m in messages:
        if m.role.lower() != "assistant":
            continue
        for block in m.content:
            if hasattr(block, "type") and block.type in ["output_text", "text"]:
                try:
                    output_text += block.text.value + "\n\n"
                except AttributeError:
                    output_text += str(block) + "\n\n"
    return output_text.strip()

def get_assistant_files(client, assistant_id: str):
    """Fetch list of files attached to the assistant (Knowledge Base)"""
    try:
        assistant = client.beta.assistants.retrieve(assistant_id)
        file_ids = []
        
        # Check for file_ids in tool_resources (newer API structure)
        if hasattr(assistant, 'tool_resources') and assistant.tool_resources:
            if hasattr(assistant.tool_resources, 'file_search') and assistant.tool_resources.file_search:
                if hasattr(assistant.tool_resources.file_search, 'vector_store_ids'):
                    # Files are in vector stores
                    vector_store_ids = assistant.tool_resources.file_search.vector_store_ids
                    for vs_id in vector_store_ids:
                        try:
                            vs_files = client.beta.vector_stores.files.list(vector_store_id=vs_id)
                            file_ids.extend([f.id for f in vs_files.data])
                        except:
                            pass
        
        # Fallback: check file_ids attribute (older API structure)
        if hasattr(assistant, 'file_ids') and assistant.file_ids:
            file_ids.extend(assistant.file_ids)
        
        # Fetch file details
        files_info = []
        for file_id in file_ids:
            try:
                file_obj = client.files.retrieve(file_id)
                files_info.append({
                    'id': file_obj.id,
                    'filename': file_obj.filename,
                    'bytes': file_obj.bytes,
                    'created_at': file_obj.created_at
                })
            except:
                pass
        
        return files_info
    except Exception as e:
        st.warning(f"Could not retrieve assistant files: {e}")
        return []

# --- Main action ---
if run_button:
    if not user_query.strip():
        st.error("❌ Please enter a query or instructions before running.")
        st.stop()

    # Extract text if Submission Document uploaded
    submission_text = ""
    file_meta = None
    
    if uploaded_file:
        with st.spinner("📄 Processing uploaded file..."):
            file_bytes = uploaded_file.read()
            filename = uploaded_file.name
            checksum = sha256_of_bytes(file_bytes)
            file_meta = {"filename": filename, "checksum": checksum}

            if filename.lower().endswith(".pdf"):
                submission_text = extract_text_from_pdf_bytes(file_bytes)
            elif filename.lower().endswith(".txt"):
                submission_text = extract_text_from_txt_bytes(file_bytes)
            elif filename.lower().endswith((".doc", ".docx")):
                submission_text = extract_text_from_docx_bytes(file_bytes)
            else:
                st.error("❌ Unsupported file type. Use PDF, TXT, DOC, or DOCX.")
                st.stop()
            
            if not submission_text.strip():
                st.error("❌ Could not extract text from the uploaded file.")
                st.stop()
            
            st.success(f"✅ File processed: {len(submission_text)} characters extracted")

    # Build user message
    if uploaded_file:
        user_message = AUDIT_PROMPT_HEADER + f"\n\n[DOCUMENT_START]\n{submission_text}\n[DOCUMENT_END]\n\n"
        if user_query:
            user_message += f"[USER_EXTRA_INSTRUCTIONS]\n{user_query}"
    else:
        user_message = KB_QUERY_PROMPT + "\n\n" + user_query

    # Run assistant
    st.info("🔄 Creating thread and running Assistant...")
    try:
        thread_id, run_id = create_thread_and_run(client, ASSISTANT_ID, user_message, file_meta)
        st.success(f"✅ Thread created: `{thread_id}` | Run started: `{run_id}`")
    except Exception as e:
        st.error(f"❌ Failed to create thread/run: {e}")
        st.stop()

    with st.spinner("⏳ Waiting for assistant to finish..."):
        run = poll_run_until_complete(client, thread_id, run_id, poll_interval_s=2, timeout_s=300)
    
    if run.status == "completed":
        st.success("✅ Analysis completed successfully!")
    elif run.status == "failed":
        st.error(f"❌ Run failed: {run.last_error if hasattr(run, 'last_error') else 'Unknown error'}")
    else:
        st.warning(f"⚠️ Run ended with status: {run.status}")

    # Fetch and display assistant messages
    try:
        messages = fetch_thread_messages(client, thread_id)
    except Exception as e:
        st.error(f"❌ Failed to fetch messages: {e}")
        st.stop()

    clean_text = extract_assistant_text(messages)
    
    if clean_text:
        with st.expander("📊 Assistant Response", expanded=True):
            st.markdown(clean_text)
        
        # Download option
        st.download_button(
            label="⬇️ Download Response",
            data=clean_text,
            file_name=f"compliance_report_{run_id[:8]}.txt",
            mime="text/plain"
        )
    else:
        st.warning("⚠️ No assistant output found.")

    # Save run metadata locally if Submission Document
    if uploaded_file:
        log_dir = "runs_log"
        os.makedirs(log_dir, exist_ok=True)
        log_name = f"{run_id}.meta.txt"
        log_path = os.path.join(log_dir, log_name)
        
        try:
            with open(log_path, "w", encoding="utf-8") as fh:
                fh.write(f"thread_id: {thread_id}\n")
                fh.write(f"run_id: {run_id}\n")
                fh.write(f"file: {filename}\n")
                fh.write(f"checksum: {checksum}\n")
                fh.write(f"status: {run.status}\n")
                fh.write(f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            st.info(f"💾 Run metadata saved to `{log_path}`")
        except Exception as e:
            st.warning(f"⚠️ Could not save metadata: {e}")

# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #666; font-size: 0.9rem;">Powered by OpenAI Assistant API | Enerzium Compliance Suite</p>',
    unsafe_allow_html=True
)