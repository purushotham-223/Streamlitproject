import streamlit as st
from groq import Groq
from prompts import SYSTEM_PROMPT
from parser import extract_code
import os
import zipfile
import io

# Set page config first
st.set_page_config(
    page_title="AI Website Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply premium visual aesthetics via custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;600;800&display=swap');
    
    /* Global Typography */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }

    /* Main Title Styling */
    .title-container {
        padding: 1rem 0;
        margin-bottom: 2rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .title-text {
        background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #f472b6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.025em;
        margin: 0;
    }
    
    .subtitle-text {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }

    /* Glassmorphic Sidebars & Form Containers */
    div[data-testid="stSidebarContent"] {
        background-color: #0f172a !important;
    }
    
    /* Styled Button Customization */
    .stButton>button {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
        color: #ffffff !important;
        border: none !important;
        padding: 0.6rem 1.8rem !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 14px 0 rgba(79, 70, 229, 0.4) !important;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px 0 rgba(79, 70, 229, 0.6) !important;
        background: linear-gradient(135deg, #4338ca 0%, #6d28d9 100%) !important;
    }
    
    .stButton>button:active {
        transform: translateY(0) !important;
    }

    /* Reset button hover specifically if needed */
    .stDownloadButton>button {
        background: rgba(30, 41, 59, 0.7) !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        box-shadow: none !important;
    }
    
    .stDownloadButton>button:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        border-color: #60a5fa !important;
        color: #60a5fa !important;
        transform: translateY(-1px) !important;
    }

    /* Live Preview card wrapper */
    .preview-header {
        background: #1e293b;
        padding: 8px 16px;
        border-top-left-radius: 12px;
        border-top-right-radius: 12px;
        border: 1px solid #334155;
        border-bottom: none;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .preview-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
    }
    
    .dot-red { background: #ef4444; }
    .dot-yellow { background: #eab308; }
    .dot-green { background: #22c55e; }
    
    .preview-url {
        color: #94a3b8;
        font-size: 0.8rem;
        font-family: monospace;
        background: #0f172a;
        padding: 2px 10px;
        border-radius: 4px;
        flex-grow: 1;
        margin-left: 10px;
        border: 1px solid #334155;
    }

    .preview-body {
        border: 1px solid #334155;
        border-bottom-left-radius: 12px;
        border-bottom-right-radius: 12px;
        overflow: hidden;
        background: #ffffff;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# Helper function to compile files into a ZIP archive
def get_zip_data(html_code, css_code, js_code):
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
        zip_file.writestr("index.html", html_code)
        zip_file.writestr("style.css", css_code)
        zip_file.writestr("script.js", js_code)
    return zip_buffer.getvalue()

# Initialize Session State to persist generated results
if "html" not in st.session_state:
    st.session_state.html = ""
if "css" not in st.session_state:
    st.session_state.css = ""
if "js" not in st.session_state:
    st.session_state.js = ""
if "result_text" not in st.session_state:
    st.session_state.result_text = ""
if "generated" not in st.session_state:
    st.session_state.generated = False

# Layout - Title Header
st.markdown("""
<div class="title-container">
    <h1 class="title-text">⚡ BoltCode AI</h1>
    <div class="subtitle-text">Instantly build, preview, and download premium responsive websites with Groq & Llama 3</div>
</div>
""", unsafe_allow_html=True)

# Split Layout
left, right = st.columns([2, 3], gap="large")

with left:
    st.subheader("🛠️ Settings & Requirements")
    
    # API Key Input (Checking env first)
    env_key = os.environ.get("GROQ_API_KEY", "")
    groq_key = st.text_input(
        "Groq API Key",
        value=env_key,
        type="password",
        placeholder="gsk_xxxxxxxxxxxxxxxxxxxxx",
        help="Register at console.groq.com to get your key. If set, this reads from your GROQ_API_KEY environment variable."
    )
    
    # Model Selection
    model_options = {
        "Llama 3.3 70B (Recommended - Smartest)": "llama-3.3-70b-versatile",
        "Llama 3.1 8B (Ultra-fast - Instant results)": "llama-3.1-8b-instant",
        "Mixtral 8x7B (Great formatter)": "mixtral-8x7b-32768",
        "Gemma 2 9B (Google Lightweight)": "gemma2-9b-it"
    }
    selected_model_label = st.selectbox(
        "AI Generation Model",
        options=list(model_options.keys()),
        index=0
    )
    selected_model = model_options[selected_model_label]
    
    # User Website Prompt Input
    website_prompt = st.text_area(
        "Website Description & Features",
        height=320,
        placeholder="""Describe your desired website...

Example:
Create a high-end glassmorphic SaaS landing page for an AI Productivity tool named 'FlowState'.
Include:
- Floating navigation header
- Hero section with gradient background, clean title, call to action buttons
- Features grid with hover card animations
- Interactive pricing calculator slider or tabs
- Clean FAQ accordion section
- Sleek footer with email signup

Use elegant deep purple, blue, and black theme colors, and custom transitions.""",
        help="Be descriptive! More specifications lead to better UI/UX and logic."
    )
    
    generate_btn = st.button("Generate Website", use_container_width=True)

    # If user hits Generate
    if generate_btn:
        if not groq_key:
            st.error("🔑 Please enter a Groq API Key to proceed.")
            st.stop()
        if not website_prompt:
            st.error("📝 Please describe the website you want to build.")
            st.stop()
            
        client = Groq(api_key=groq_key)
        
        with st.spinner("🚀 Building structure, styling, and interactivity..."):
            try:
                # Streaming client completions
                stream = client.chat.completions.create(
                    model=selected_model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": website_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=8192,
                    top_p=0.9,
                    stream=True
                )
                
                # Setup streaming visuals
                status_block = st.empty()
                code_stream_block = st.empty()
                
                result = ""
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        result += chunk.choices[0].delta.content
                        status_block.markdown("✍️ *Coding layout, styles, and scripts in real-time...*")
                        # Preview trailing lines of stream for visual feedback
                        code_stream_block.code(result[-600:] + "█", language="html")
                        
                status_block.empty()
                code_stream_block.empty()
                
                # Process the completed string
                html, css, js = extract_code(result)
                
                if not html and not css and not js:
                    st.error("⚠️ Parsing error. The model returned code in an unexpected format. Please try again.")
                    st.stop()
                
                # Update Session State
                st.session_state.html = html
                st.session_state.css = css
                st.session_state.js = js
                st.session_state.result_text = result
                st.session_state.generated = True
                
                # Write to disk locally under generated/
                os.makedirs("generated", exist_ok=True)
                with open("generated/index.html", "w", encoding="utf-8") as f:
                    f.write(html)
                with open("generated/style.css", "w", encoding="utf-8") as f:
                    f.write(css)
                with open("generated/script.js", "w", encoding="utf-8") as f:
                    f.write(js)
                    
                st.success("🎉 Website generated successfully!")
                
            except Exception as e:
                st.error(f"❌ Error communicating with Groq: {str(e)}")
                st.stop()

# Right Pane: Preview and Code View
with right:
    if st.session_state.generated:
        st.subheader("🖥️ Interactive Preview")
        
        # Build iframe structure
        preview_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
            {st.session_state.css}
            </style>
        </head>
        <body>
            {st.session_state.html}
            <script>
            {st.session_state.js}
            </script>
        </body>
        </html>
        """
        
        # Display responsive mock browser card
        st.markdown("""
        <div class="preview-header">
            <div class="preview-dot dot-red"></div>
            <div class="preview-dot dot-yellow"></div>
            <div class="preview-dot dot-green"></div>
            <div class="preview-url">localhost:8080/index.html</div>
        </div>
        """, unsafe_allow_html=True)
        
        with st.container():
            st.markdown('<div class="preview-body">', unsafe_allow_html=True)
            st.components.v1.html(
                preview_html,
                height=520,
                scrolling=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Action Buttons and Tabs
        col_zip, col_info = st.columns([2, 3])
        with col_zip:
            # Package all files as ZIP
            zip_bytes = get_zip_data(
                st.session_state.html,
                st.session_state.css,
                st.session_state.js
            )
            st.download_button(
                label="📦 Download Complete Website (.ZIP)",
                data=zip_bytes,
                file_name="bolt_website.zip",
                mime="application/zip",
                use_container_width=True
            )
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Code display tabs
        tab_html, tab_css, tab_js = st.tabs(["HTML", "CSS", "JavaScript"])
        
        with tab_html:
            st.code(st.session_state.html, language="html")
            st.download_button(
                label="📥 Download index.html",
                data=st.session_state.html,
                file_name="index.html",
                mime="text/html",
                use_container_width=True
            )
            
        with tab_css:
            st.code(st.session_state.css, language="css")
            st.download_button(
                label="📥 Download style.css",
                data=st.session_state.css,
                file_name="style.css",
                mime="text/css",
                use_container_width=True
            )
            
        with tab_js:
            st.code(st.session_state.js, language="javascript")
            st.download_button(
                label="📥 Download script.js",
                data=st.session_state.js,
                file_name="script.js",
                mime="text/javascript",
                use_container_width=True
            )
    else:
        # Initial empty state for right column
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.info("💡 Fill out the settings on the left and click **Generate Website** to build, preview, and review code!")
