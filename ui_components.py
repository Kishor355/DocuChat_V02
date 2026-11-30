"""
🎨 UI Components & Styling
============================
Premium Streamlit UI components with custom CSS.
Clean light theme with indigo accents and smooth animations.
"""

import re
import textwrap

import streamlit as st
from config import SUPPORTED_EXTENSIONS


def html_block(markup: str) -> None:
    """
    Render an HTML block safely.

    Streamlit runs the string through a Markdown parser, which has two traps
    for HTML written in indented Python source:

    1. Any line indented four or more spaces becomes an indented code block,
       so the tags are shown as literal text.
    2. A blank line ends an HTML block, so anything after it is parsed as a
       fresh (and still indented) block.

    Removing the common indent, the remaining per-line indent and any blank
    lines makes the markup render identically however it is written here.
    """
    text = textwrap.dedent(markup).strip()
    text = re.sub(r"\n\s*\n+", "\n", text)   # blank lines break HTML blocks
    text = re.sub(r"(?m)^[ \t]+", "", text)  # no line may look like code
    st.markdown(text, unsafe_allow_html=True)


def inject_custom_css():
    """Inject premium custom CSS into the Streamlit app."""
    html_block("""
    <style>
    /* ============================================ */
    /*  Google Fonts Import                         */
    /* ============================================ */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* ============================================ */
    /*  Root Variables                               */
    /* ============================================ */
    :root {
        --bg-primary: #0b0f19;
        --bg-secondary: #111827;
        --bg-card: #101624;
        --bg-glass: rgba(15, 23, 42, 0.78);
        --border-light: rgba(148, 163, 184, 0.16);
        --border-hover: rgba(167, 139, 250, 0.38);
        --text-primary: #f1f5f9;
        --text-secondary: #cbd5e1;
        --text-muted: #94a3b8;
        --accent-indigo: #a78bfa;
        --accent-indigo-light: #c4b5fd;
        --accent-violet: #8b5cf6;
        --accent-teal: #67e8f9;
        --accent-emerald: #34d399;
        --gradient-primary: linear-gradient(120deg, #8b5cf6 0%, #6366f1 55%, #22d3ee 100%);
        --gradient-accent: linear-gradient(120deg, #22d3ee 0%, #818cf8 100%);
        --gradient-warm: linear-gradient(120deg, #a78bfa 0%, #22d3ee 100%);
        --shadow-sm: 0 8px 24px rgba(0, 0, 0, 0.24);
        --shadow-md: 0 16px 40px rgba(0, 0, 0, 0.34);
        --shadow-glow: 0 0 36px rgba(124, 58, 237, 0.18);
        --radius-sm: 8px;
        --radius-md: 12px;
        --radius-lg: 16px;
        --radius-xl: 20px;
    }
    
    /* ============================================ */
    /*  Global Styles                                */
    /* ============================================ */
    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    
    /* Hide Streamlit's default header/footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* ============================================ */
    /*  Sidebar Styling                              */
    /* ============================================ */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%) !important;
        border-right: 1px solid #e6eaf2 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0.75rem;
    }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.35rem 0 1rem;
        margin-bottom: 0.25rem;
        border-bottom: 1px solid var(--border-light);
    }

    .sidebar-brand-mark {
        display: grid;
        place-items: center;
        width: 2.5rem;
        height: 2.5rem;
        flex: 0 0 2.5rem;
        border-radius: 0.8rem;
        background: var(--gradient-primary);
        color: #ffffff;
        font-size: 0.8rem;
        font-weight: 800;
        letter-spacing: 0.04em;
        box-shadow: 0 4px 10px rgba(79, 70, 229, 0.2);
    }

    .sidebar-brand-name {
        color: var(--text-primary);
        font-size: 1rem;
        font-weight: 700;
        line-height: 1.25;
    }

    .sidebar-brand-caption {
        margin-top: 0.15rem;
        color: var(--text-muted);
        font-size: 0.62rem;
        font-weight: 700;
        letter-spacing: 0.11em;
    }

    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: var(--text-secondary);
        font-size: 0.78rem;
        font-weight: 650;
    }

    section[data-testid="stSidebar"] [data-testid="stRadioGroup"] {
        gap: 0.45rem;
    }

    section[data-testid="stSidebar"] [data-testid="stRadioOption"] {
        min-height: 2.7rem;
        padding: 0.55rem 0.7rem;
        border: 1px solid var(--border-light);
        border-radius: 0.75rem;
        background: #ffffff;
        transition: border-color 0.18s ease, background 0.18s ease, box-shadow 0.18s ease;
    }

    section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
        border-color: rgba(79, 70, 229, 0.55);
        background: rgba(79, 70, 229, 0.055);
        box-shadow: 0 2px 8px rgba(79, 70, 229, 0.07);
    }

    section[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {
        border-color: rgba(79, 70, 229, 0.35);
    }

    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #64748b;
        font-size: 0.74rem;
        line-height: 1.5;
    }

    section[data-testid="stSidebar"] hr {
        border-color: #e8ebf2;
        margin: 0.3rem 0;
    }
    
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
    }
    
    /* ============================================ */
    /*  Header Banner                                */
    /* ============================================ */
    .app-header {
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.06) 0%, rgba(124, 58, 237, 0.06) 50%, rgba(13, 148, 136, 0.04) 100%);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-xl);
        padding: 2rem 2.5rem;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow-sm);
    }
    
    .app-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--gradient-primary);
    }
    
    .app-header h1 {
        font-family: 'Inter', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0 0 0.3rem 0;
        letter-spacing: -0.02em;
    }
    
    .app-header p {
        color: var(--text-secondary);
        font-size: 1rem;
        margin: 0;
        font-weight: 400;
    }
    
    /* ============================================ */
    /*  Source Citation Cards                         */
    /* ============================================ */
    .source-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 0.8rem 1rem;
        margin: 0.4rem 0;
        font-size: 0.85rem;
        transition: all 0.2s ease;
    }
    
    .source-card:hover {
        border-color: rgba(79, 70, 229, 0.3);
        box-shadow: var(--shadow-sm);
    }
    
    .source-card .source-name {
        color: var(--accent-teal);
        font-weight: 600;
        font-size: 0.8rem;
    }
    
    .source-card .source-text {
        color: var(--text-secondary);
        margin-top: 0.3rem;
        font-size: 0.82rem;
        line-height: 1.5;
    }
    
    /* ============================================ */
    /*  Status Cards                                 */
    /* ============================================ */
    .status-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 1rem 1.2rem;
        margin: 0.5rem 0;
    }
    
    .status-card.success {
        border-left: 3px solid var(--accent-emerald);
        background: rgba(5, 150, 105, 0.04);
    }
    
    .status-card.info {
        border-left: 3px solid var(--accent-indigo);
        background: rgba(79, 70, 229, 0.04);
    }
    
    .status-card.warning {
        border-left: 3px solid #f59e0b;
        background: rgba(245, 158, 11, 0.04);
    }
    
    .status-card.error {
        border-left: 3px solid #ef4444;
        background: rgba(239, 68, 68, 0.04);
    }
    
    /* ============================================ */
    /*  Connection Status Pill                        */
    /* ============================================ */
    .conn-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        width: 100%;
        box-sizing: border-box;
        border-radius: 0.7rem;
        padding: 0.5rem 0.7rem;
        font-size: 0.78rem;
        font-weight: 500;
        margin: 0.15rem 0;
    }
    
    .conn-pill.ok {
        background: rgba(5, 150, 105, 0.08);
        border: 1px solid rgba(5, 150, 105, 0.25);
        color: var(--accent-emerald);
    }
    
    .conn-pill.bad {
        background: rgba(239, 68, 68, 0.08);
        border: 1px solid rgba(239, 68, 68, 0.25);
        color: #dc2626;
    }

    .conn-pill.unknown {
        background: rgba(100, 116, 139, 0.08);
        border: 1px solid rgba(100, 116, 139, 0.25);
        color: var(--text-secondary);
    }
    
    /* ============================================ */
    /*  File Upload Area                             */
    /* ============================================ */
    section[data-testid="stFileUploader"] {
        border: 2px dashed rgba(79, 70, 229, 0.25) !important;
        border-radius: var(--radius-lg) !important;
        background: rgba(79, 70, 229, 0.02) !important;
        transition: all 0.3s ease !important;
    }
    
    section[data-testid="stFileUploader"]:hover {
        border-color: rgba(79, 70, 229, 0.45) !important;
        background: rgba(79, 70, 229, 0.04) !important;
    }
    
    /* ============================================ */
    /*  Buttons                                      */
    /* ============================================ */
    .stButton > button {
        background: var(--gradient-primary) !important;
        color: white !important;
        border: none !important;
        border-radius: var(--radius-md) !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        padding: 0.5rem 1.5rem !important;
        transition: all 0.3s ease !important;
        letter-spacing: 0.01em !important;
        box-shadow: 0 2px 8px rgba(79, 70, 229, 0.25) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 16px rgba(79, 70, 229, 0.35) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0) !important;
    }
    
    /* ============================================ */
    /*  Metrics / Stats                              */
    /* ============================================ */
    .model-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.45rem 0.85rem;
        border-radius: 10px;
        font-size: 0.82rem;
        font-weight: 600;
        background: rgba(99, 102, 241, 0.12);
        border: 1px solid rgba(99, 102, 241, 0.40);
        color: #3730a3;
        margin: 0 0.4rem 0.4rem 0;
        white-space: nowrap;
    }
    .model-badge .k { color: #6366f1; font-weight: 600; }
    .model-badge.local { background: rgba(16, 185, 129, 0.14); border-color: rgba(16, 185, 129, 0.45); color: #065f46; }
    .model-badge.local .k { color: #059669; }
    .model-badge.api { background: rgba(245, 158, 11, 0.16); border-color: rgba(245, 158, 11, 0.45); color: #92400e; }
    .model-badge.api .k { color: #b45309; }

    .stat-pill {
        display: inline-block;
        background: rgba(79, 70, 229, 0.08);
        border: 1px solid rgba(79, 70, 229, 0.15);
        border-radius: 20px;
        padding: 0.3rem 0.8rem;
        font-size: 0.78rem;
        color: var(--accent-indigo);
        font-weight: 500;
        margin: 0.2rem;
    }
    
    /* ============================================ */
    /*  Document List                                 */
    /* ============================================ */
    .doc-item {
        background: var(--bg-primary);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-sm);
        padding: 0.6rem 0.8rem;
        margin: 0.3rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.85rem;
        color: var(--text-secondary);
        transition: all 0.2s ease;
    }
    
    .doc-item:hover {
        background: rgba(79, 70, 229, 0.03);
        border-color: rgba(79, 70, 229, 0.2);
    }
    
    .doc-icon {
        font-size: 1.1rem;
    }
    
    /* ============================================ */
    /*  Expander (Source Citations)                   */
    /* ============================================ */
    .streamlit-expanderHeader {
        background: var(--bg-secondary) !important;
        border: 1px solid var(--border-light) !important;
        border-radius: var(--radius-md) !important;
        font-size: 0.85rem !important;
        color: var(--text-secondary) !important;
    }
    
    /* ============================================ */
    /*  Chat Input                                   */
    /* ============================================ */
    .stChatInput > div {
        border: 1px solid var(--border-light) !important;
        border-radius: var(--radius-lg) !important;
        background: var(--bg-primary) !important;
        box-shadow: var(--shadow-sm) !important;
    }
    
    .stChatInput > div:focus-within {
        border-color: rgba(79, 70, 229, 0.5) !important;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.08) !important;
    }
    
    /* ============================================ */
    /*  Scrollbar                                    */
    /* ============================================ */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: transparent;
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(79, 70, 229, 0.2);
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(79, 70, 229, 0.35);
    }
    
    /* ============================================ */
    /*  Welcome Screen                               */
    /* ============================================ */
    .welcome-container {
        text-align: center;
        padding: 3rem 2rem;
        animation: fadeIn 0.5s ease-out;
    }
    
    .welcome-container h2 {
        font-size: 1.8rem;
        font-weight: 700;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.8rem;
    }
    
    .welcome-container p {
        color: var(--text-secondary);
        font-size: 1rem;
        max-width: 500px;
        margin: 0 auto 2rem auto;
        line-height: 1.6;
    }
    
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.9rem;
        max-width: 900px;
        margin: 0 auto;
    }
    @media (max-width: 1100px) {
        .feature-grid { grid-template-columns: repeat(2, 1fr); }
    }
    
    .feature-card {
        background: var(--bg-primary);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 1.2rem;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: var(--shadow-sm);
    }
    
    .feature-card:hover {
        transform: translateY(-3px);
        border-color: rgba(79, 70, 229, 0.25);
        box-shadow: var(--shadow-md);
    }
    
    .feature-card .feature-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }
    
    .feature-card .feature-title {
        font-weight: 600;
        color: var(--text-primary);
        font-size: 0.9rem;
        margin-bottom: 0.3rem;
    }
    
    .feature-card .feature-desc {
        color: var(--text-muted);
        font-size: 0.78rem;
        line-height: 1.4;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* ============================================ */
    /*  Divider                                      */
    /* ============================================ */
    .gradient-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--border-light), transparent);
        border: none;
        margin: 1.5rem 0;
    }

    /* Cinematic dark interface */
    html, body {
        background: #080b13;
        color: var(--text-primary);
    }

    .stApp {
        color: var(--text-primary);
        background:
            radial-gradient(ellipse at 74% 8%, rgba(91, 33, 182, 0.16), transparent 34rem),
            radial-gradient(ellipse at 4% 72%, rgba(8, 145, 178, 0.07), transparent 30rem),
            #080b13 !important;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: transparent !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1380px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(13, 17, 29, 0.98), rgba(8, 11, 19, 0.98)) !important;
        border-right: 1px solid rgba(148, 163, 184, 0.12) !important;
        box-shadow: 12px 0 42px rgba(0, 0, 0, 0.16);
    }

    section[data-testid="stSidebar"] [data-testid="stRadioOption"] {
        color: #cbd5e1;
        border-color: rgba(148, 163, 184, 0.16);
        background: rgba(17, 24, 39, 0.72);
    }

    section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
        color: #f5f3ff;
        border-color: rgba(167, 139, 250, 0.54);
        background: linear-gradient(100deg, rgba(124, 58, 237, 0.2), rgba(59, 130, 246, 0.08));
        box-shadow: inset 0 0 22px rgba(124, 58, 237, 0.08), 0 4px 16px rgba(0, 0, 0, 0.16);
    }

    section[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {
        border-color: rgba(167, 139, 250, 0.52);
        background-color: rgba(30, 41, 59, 0.8);
    }

    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #cbd5e1;
    }

    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #94a3b8;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(148, 163, 184, 0.12);
    }

    .sidebar-brand {
        border-color: rgba(148, 163, 184, 0.14);
    }

    .sidebar-brand-name {
        color: #f1f5f9;
    }

    .sidebar-brand-caption {
        color: #818da3;
    }

    .sidebar-credit {
        position: relative;
        overflow: hidden;
        margin-top: 0.85rem;
        padding: 0.9rem 1rem;
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 0.85rem;
        background:
            radial-gradient(ellipse at 100% 0%, rgba(124, 58, 237, 0.14), transparent 70%),
            linear-gradient(135deg, rgba(17, 24, 39, 0.92), rgba(11, 15, 25, 0.92));
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18), inset 0 1px rgba(255, 255, 255, 0.035);
        transition: border-color 180ms ease, box-shadow 180ms ease, transform 180ms ease;
    }

    .sidebar-credit::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(167, 139, 250, 0.8), rgba(103, 232, 249, 0.45), transparent);
    }

    .sidebar-credit:hover {
        transform: translateY(-2px);
        border-color: rgba(167, 139, 250, 0.38);
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.26), 0 0 22px rgba(124, 58, 237, 0.09);
    }

    .sidebar-credit-byline {
        display: flex;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 0.32rem;
        color: #aab6cb;
        font-size: 0.72rem;
    }

    .sidebar-credit-name {
        color: #e9e3ff;
        background: linear-gradient(100deg, #c4b5fd, #a5f3fc);
        background-clip: text;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.01em;
    }

    .sidebar-credit-powered {
        margin-top: 0.38rem;
        color: #8491a8;
        font-size: 0.66rem;
        letter-spacing: 0.015em;
    }

    .sidebar-credit-powered span {
        color: #b7c3d8;
    }

    .app-header {
        min-height: 225px;
        display: flex;
        align-items: center;
        padding: 2.8rem 3rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(148, 163, 184, 0.17);
        border-radius: 1.5rem;
        background:
            radial-gradient(ellipse at 88% 40%, rgba(124, 58, 237, 0.23), transparent 28rem),
            linear-gradient(120deg, rgba(18, 24, 40, 0.98), rgba(11, 15, 26, 0.92));
        box-shadow: 0 26px 70px rgba(0, 0, 0, 0.35), inset 0 1px rgba(255, 255, 255, 0.04);
    }

    .app-header::before {
        height: 2px;
        opacity: 0.9;
        background: var(--gradient-primary);
    }

    .app-header::after {
        content: "DC";
        position: absolute;
        right: 3rem;
        bottom: -3.2rem;
        color: rgba(226, 232, 240, 0.035);
        font-size: clamp(9rem, 19vw, 17rem);
        font-weight: 800;
        letter-spacing: -0.12em;
        line-height: 1;
        pointer-events: none;
    }

    .hero-copy {
        position: relative;
        z-index: 1;
    }

    .hero-eyebrow {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        margin-bottom: 1rem;
        color: #a5b4fc;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.19em;
        text-transform: uppercase;
    }

    .hero-dot {
        width: 0.42rem;
        height: 0.42rem;
        border-radius: 50%;
        background: #67e8f9;
        box-shadow: 0 0 14px rgba(103, 232, 249, 0.8);
    }

    .app-header h1 {
        margin-bottom: 0.55rem;
        color: #f8fafc;
        background: linear-gradient(110deg, #ffffff 12%, #ddd6fe 58%, #a5f3fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: clamp(2.4rem, 5vw, 3.7rem);
        letter-spacing: -0.055em;
        line-height: 1.05;
    }

    .app-header p {
        max-width: 40rem;
        color: #aab6cb;
        font-size: 1rem;
        line-height: 1.6;
    }

    .model-badge {
        padding: 0.52rem 0.85rem;
        border-color: rgba(167, 139, 250, 0.28);
        background: rgba(124, 58, 237, 0.12);
        color: #e9e3ff;
        border-radius: 999px;
        font-size: 0.72rem;
        letter-spacing: 0.02em;
    }

    .model-badge .k {
        color: #c4b5fd;
        font-size: 0.63rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
    }

    .model-badge.local {
        border-color: rgba(34, 211, 238, 0.24);
        background: rgba(8, 145, 178, 0.1);
        color: #cffafe;
    }

    .model-badge.local .k {
        color: #67e8f9;
    }

    .welcome-container {
        padding: 2.5rem 0.7rem;
        text-align: left;
    }

    .welcome-container h2 {
        margin-bottom: 0.55rem;
        color: #f1f5f9;
        background: none;
        -webkit-text-fill-color: initial;
        font-size: clamp(1.5rem, 2.4vw, 2rem);
        letter-spacing: -0.035em;
    }

    .welcome-container p {
        max-width: none;
        margin: 0 0 1.6rem;
        color: #94a3b8;
        font-size: 0.92rem;
    }

    .feature-grid {
        max-width: none;
        gap: 0.85rem;
    }

    .feature-card {
        min-height: 188px;
        padding: 1.2rem 1.25rem;
        border-color: rgba(148, 163, 184, 0.15);
        border-radius: 1rem;
        background:
            linear-gradient(145deg, rgba(19, 26, 43, 0.94), rgba(11, 15, 25, 0.96));
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.2), inset 0 1px rgba(255, 255, 255, 0.035);
        text-align: left;
    }

    .feature-card:hover {
        transform: translateY(-4px);
        border-color: rgba(167, 139, 250, 0.42);
        box-shadow: 0 18px 44px rgba(0, 0, 0, 0.3), 0 0 28px rgba(124, 58, 237, 0.09);
    }

    .feature-card .feature-icon {
        display: grid;
        place-items: center;
        width: 2rem;
        height: 2rem;
        margin: 0 0 1.15rem;
        border: 1px solid rgba(167, 139, 250, 0.25);
        border-radius: 0.65rem;
        background: rgba(124, 58, 237, 0.12);
        color: #c4b5fd;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.04em;
    }

    .feature-card .feature-title {
        margin-bottom: 0.45rem;
        color: #e2e8f0;
        font-size: 0.9rem;
    }

    .feature-card .feature-desc {
        color: #94a3b8;
        font-size: 0.78rem;
        line-height: 1.55;
    }

    .status-card {
        border-color: rgba(148, 163, 184, 0.16);
        border-radius: 0.9rem;
        background: rgba(17, 24, 39, 0.74);
        color: #cbd5e1;
    }

    .status-card.info {
        border-left-color: #8b5cf6;
        background: rgba(124, 58, 237, 0.08);
    }

    .status-card.warning {
        background: rgba(245, 158, 11, 0.08);
    }

    .conn-pill.ok,
    .conn-pill.bad,
    .conn-pill.unknown {
        border-color: rgba(148, 163, 184, 0.18);
        background: rgba(15, 23, 42, 0.78);
        color: #cbd5e1;
    }

    section[data-testid="stFileUploader"] {
        border-color: rgba(139, 92, 246, 0.35) !important;
        border-radius: 1rem !important;
        background: rgba(15, 23, 42, 0.5) !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        border-color: rgba(148, 163, 184, 0.22) !important;
        background: rgba(17, 24, 39, 0.82) !important;
        color: #cbd5e1 !important;
    }

    [data-testid="stFileUploaderDropzone"] button {
        border-color: rgba(167, 139, 250, 0.4) !important;
        background: rgba(124, 58, 237, 0.13) !important;
        color: #e9e3ff !important;
    }

    .stButton > button {
        border: 1px solid rgba(196, 181, 253, 0.18) !important;
        border-radius: 0.75rem !important;
        background: linear-gradient(110deg, #7c3aed, #4f46e5 62%, #2563eb) !important;
        box-shadow: 0 8px 22px rgba(79, 70, 229, 0.22) !important;
    }

    .stButton > button:hover {
        border-color: rgba(196, 181, 253, 0.5) !important;
        box-shadow: 0 10px 28px rgba(79, 70, 229, 0.34) !important;
    }

    .doc-item,
    .source-card {
        border-color: rgba(148, 163, 184, 0.16);
        background: rgba(17, 24, 39, 0.8);
        color: #cbd5e1;
    }

    .source-card .source-text {
        color: #aab6cb;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid rgba(148, 163, 184, 0.12);
        border-radius: 1rem;
        background: rgba(15, 23, 42, 0.65);
    }

    .stChatInput > div {
        border-color: rgba(148, 163, 184, 0.2) !important;
        background: rgba(15, 23, 42, 0.94) !important;
        box-shadow: 0 10px 32px rgba(0, 0, 0, 0.25) !important;
    }

    .stChatInput textarea,
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {
        color: #f1f5f9 !important;
    }

    .stChatInput textarea::placeholder {
        color: #7c8aa3 !important;
    }

    [data-testid="stExpander"] {
        border-color: rgba(148, 163, 184, 0.15) !important;
        border-radius: 0.9rem !important;
        background: rgba(15, 23, 42, 0.55) !important;
    }

    [data-testid="stAlert"] {
        border-radius: 0.9rem;
        background: rgba(17, 24, 39, 0.92);
    }

    @media (max-width: 760px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1rem 1rem 3rem;
        }

        .app-header {
            min-height: 190px;
            padding: 2rem 1.5rem;
        }

        .app-header::after {
            right: 1rem;
            font-size: 9rem;
        }

        .feature-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        .feature-card {
            min-height: 170px;
            padding: 1rem;
        }
    }
    </style>
    """)


# ── UI Helper Functions ──────────────────────────────────────────

def render_sidebar_brand():
    """Render the compact sidebar brand block."""
    html_block("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-mark">DC</div>
        <div>
            <div class="sidebar-brand-name">DocuChat AI</div>
            <div class="sidebar-brand-caption">DOCUMENT WORKSPACE</div>
        </div>
    </div>
    """)


def render_sidebar_credit():
    """Render the highlighted portfolio attribution in the sidebar."""
    html_block("""
    <div class="sidebar-credit" aria-label="Built by Kishor Khambat, powered by LangChain and Streamlit">
        <div class="sidebar-credit-byline">
            <span>Built by</span>
            <strong class="sidebar-credit-name">Kishor Khambat</strong>
        </div>
        <div class="sidebar-credit-powered">Powered by <span>LangChain</span> &amp; <span>Streamlit</span></div>
    </div>
    """)


def render_header(answer_mode: str):
    """Render the app header banner."""
    subtitle = (
        "Upload documents and ask questions — cloud AI generates answers"
        if answer_mode == "ai"
        else "Search your documents locally — no cloud AI answers"
    )
    html_block(f"""
    <div class="app-header">
        <div class="hero-copy">
            <div class="hero-eyebrow"><span class="hero-dot"></span> Your private document workspace</div>
            <h1>DocuChat AI</h1>
            <p>{subtitle}</p>
        </div>
    </div>
    """)


def render_welcome(answer_mode: str):
    """Render the welcome screen with feature cards."""
    if answer_mode == "ai":
        answer_title = "AI-Powered Answers"
        answer_description = "Cloud AI answers questions using your document passages"
        conversation_title = "Conversational"
        conversation_description = "Ask follow-up questions about your documents"
    else:
        answer_title = "Local Vector Search"
        answer_description = "Find relevant passages without sending data to an AI service"
        conversation_title = "Passage Results"
        conversation_description = "See matching document excerpts with source citations"

    html_block(f"""
    <div class="welcome-container">
        <h2>Welcome to DocuChat AI</h2>
        <p>Upload your documents in the sidebar to get started.</p>
        
        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-icon">01</div>
                <div class="feature-title">Multi-Format</div>
                <div class="feature-desc">PDF, Word, Excel, CSV, TXT, and Markdown files supported</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">02</div>
                <div class="feature-title">{answer_title}</div>
                <div class="feature-desc">{answer_description}</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">03</div>
                <div class="feature-title">Source Citations</div>
                <div class="feature-desc">Every answer includes references to source documents</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">04</div>
                <div class="feature-title">{conversation_title}</div>
                <div class="feature-desc">{conversation_description}</div>
            </div>
        </div>
    </div>
    """)


def render_source_citations(sources):
    """Render source document citations in an expandable section."""
    if not sources:
        return

    with st.expander(f"📖 Source Citations ({len(sources)} references)", expanded=False):
        seen = set()
        for doc in sources:
            source_name = doc.metadata.get("source", "Unknown")
            page = doc.metadata.get("page")
            chunk_idx = doc.metadata.get("chunk_index", "?")
            preview = doc.page_content[:200].replace("\n", " ")

            # De-duplicate
            key = f"{source_name}_{page}_{chunk_idx}"
            if key in seen:
                continue
            seen.add(key)

            location = f"page {page}" if page else f"Chunk #{chunk_idx}"
            html_block(f"""
            <div class="source-card">
                <div class="source-name">📄 {source_name} — {location}</div>
                <div class="source-text">{preview}...</div>
            </div>
            """)


def render_status(message: str, status_type: str = "info"):
    """Render a status card. status_type: info, success, warning, error"""
    html_block(f"""
    <div class="status-card {status_type}">
        {message}
    </div>
    """)


def render_connection_status(ok: bool | None, message: str):
    """Render the API connection status pill."""
    cls = "ok" if ok is True else "bad" if ok is False else "unknown"
    icon = "🟢" if ok is True else "🔴" if ok is False else "⚪"
    st.markdown(
        f'<div class="conn-pill {cls}">{icon} {message}</div>',
        unsafe_allow_html=True,
    )


def render_engine_badges(answer_mode: str):
    """Show whether answers are AI-generated or found with local search."""
    if answer_mode == "ai":
        answer_badge = '<span class="model-badge"><span class="k">🧠 Answer mode</span> Cloud AI</span>'
    else:
        answer_badge = '<span class="model-badge local"><span class="k">💻 Answer mode</span> Local only</span>'
    html_block(f"""
        <div>
            {answer_badge}
            <span class="model-badge local">📚 <span class="k">Index</span> On-device vector search</span>
        </div>
        """)


def render_example_questions(questions: list[str]):
    """Render clickable example-question chips. Returns the chosen question."""
    st.caption("💡 Try asking:")
    cols = st.columns(len(questions))
    chosen = None
    for i, (col, q) in enumerate(zip(cols, questions)):
        with col:
            if st.button(q, key=f"example_q_{i}", use_container_width=True):
                chosen = q
    return chosen


def render_document_list(filenames: list):
    """Render the list of uploaded documents in the sidebar."""
    icon_map = {
        ".pdf": "📕",
        ".docx": "📘",
        ".xlsx": "📗",
        ".csv": "📊",
        ".txt": "📝",
        ".md": "📝",
    }

    for name in filenames:
        ext = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
        icon = icon_map.get(ext, "📄")
        html_block(f"""
        <div class="doc-item">
            <span class="doc-icon">{icon}</span>
            <span>{name}</span>
        </div>
        """)


def render_stats(num_docs: int, num_chunks: int):
    """Render document statistics pills."""
    html_block(f"""
    <div style="margin: 0.5rem 0;">
        <span class="stat-pill">📄 {num_docs} document{'s' if num_docs != 1 else ''}</span>
        <span class="stat-pill">🧩 {num_chunks} chunks</span>
    </div>
    """)


def render_divider():
    """Render a gradient divider."""
    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)


def get_file_extensions():
    """Get list of supported file extensions for the file uploader."""
    return list(SUPPORTED_EXTENSIONS.keys())
