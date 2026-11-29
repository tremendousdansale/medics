import streamlit as st
from services.fda_client import FDAClient
from services.recall_checker import RecallChecker
from services.ai_translator import AITranslator
from services.search_history import save_search, load_history, HISTORY_FILE
from datetime import datetime
import json

# Page Configuration
st.set_page_config(
    page_title="TREMENDIX | AI Medication Translator",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Services
@st.cache_resource
def get_services():
    return AITranslator(), FDAClient(), RecallChecker()

translator, fda_client, recall_checker = get_services()

# Modern, Responsive Custom CSS
st.markdown("""
<style>
/* Import Google Fonts */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* App Header Styling */
.hero-wrapper {
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.08) 0%, rgba(20, 184, 166, 0.02) 100%);
    border: 1px solid rgba(13, 148, 136, 0.2);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 24px;
}

.hero-title {
    font-size: 2.2rem;
    font-weight: 800;
    color: #0f766e;
    letter-spacing: -0.02em;
    margin: 0;
    line-height: 1.2;
}

.hero-subtitle {
    font-size: 1.05rem;
    color: #4b5563;
    margin-top: 8px;
    margin-bottom: 14px;
}

.badge-pill-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 10px;
}

.badge-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.82rem;
    font-weight: 600;
    background-color: rgba(13, 148, 136, 0.12);
    color: #0f766e;
    border: 1px solid rgba(13, 148, 136, 0.25);
}

/* AI Explanation Box */
.ai-box {
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.07) 0%, rgba(14, 165, 233, 0.05) 100%);
    border: 1.5px solid rgba(13, 148, 136, 0.35);
    border-left: 5px solid #0d9488;
    border-radius: 14px;
    padding: 20px 24px;
    margin: 18px 0 24px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.03);
}

.ai-box-title {
    font-size: 1.15rem;
    font-weight: 700;
    color: #0f766e;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.ai-box-content {
    font-size: 1.05rem;
    line-height: 1.65;
    color: inherit;
}

/* Info Cards */
.info-card {
    background: rgba(255, 255, 255, 0.6);
    border: 1px solid rgba(229, 231, 235, 0.8);
    border-radius: 12px;
    padding: 18px 20px;
    height: 100%;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
}

/* Recall Alert Banner */
.recall-alert-card {
    background: linear-gradient(135deg, #fef2f2 0%, #fff1f2 100%);
    border: 1.5px solid #fecaca;
    border-left: 5px solid #ef4444;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 20px;
    color: #991b1b;
}

.recall-safe-card {
    background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 100%);
    border: 1.5px solid #bbf7d0;
    border-left: 5px solid #22c55e;
    border-radius: 12px;
    padding: 14px 20px;
    margin-bottom: 20px;
    color: #166534;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 10px;
}

/* Custom Button Styling */
div.stButton > button:first-child {
    background-color: #0d9488;
    color: white;
    font-weight: 600;
    border: none;
    border-radius: 10px;
    padding: 8px 18px;
    transition: all 0.2s ease;
    box-shadow: 0 2px 6px rgba(13, 148, 136, 0.25);
}

div.stButton > button:first-child:hover {
    background-color: #0f766e;
    box-shadow: 0 4px 12px rgba(13, 148, 136, 0.35);
    transform: translateY(-1px);
}

/* History Card */
.history-item {
    background: rgba(243, 244, 246, 0.5);
    border: 1px solid rgba(229, 231, 235, 0.8);
    border-radius: 8px;
    padding: 8px 12px;
    margin-bottom: 8px;
}

/* Responsive adjustments */
@media (max-width: 768px) {
    .hero-title {
        font-size: 1.6rem;
    }
    .hero-wrapper {
        padding: 16px 18px;
    }
}
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR: BRAND & SEARCH HISTORY -----------------
with st.sidebar:
    st.markdown("## 💊 TREMENDIX")
    st.caption("AI Medication Information & Safety")
    st.markdown("<hr style='margin: 8px 0 16px 0;'>", unsafe_allow_html=True)
    st.markdown("### 📋 Search History")
    
    history = load_history()
    
    if history:
        recent_searches = list(reversed(history[-10:]))
        st.caption(f"Showing {len(recent_searches)} of {len(history)} searches")
        st.markdown("<hr style='margin: 8px 0 16px 0;'>", unsafe_allow_html=True)
        
        for entry in recent_searches:
            medication = entry.get("medication", "Unknown")
            timestamp = entry.get("timestamp", "")
            
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp)
                    formatted_time = dt.strftime("%b %d, %I:%M %p")
                except Exception:
                    formatted_time = timestamp
            else:
                formatted_time = "Recent"
            
            col1, col2 = st.columns([5, 1])
            with col1:
                if st.button(f"💊 {medication}", key=f"hist_{medication}_{timestamp}", use_container_width=True):
                    st.session_state["search_input"] = medication
                    st.rerun()
                st.caption(f"🕐 {formatted_time}")
            
            with col2:
                if st.button("✕", key=f"del_{medication}_{timestamp}", help="Delete item"):
                    history = [h for h in history if h.get("timestamp") != timestamp]
                    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                        json.dump(history, f, indent=2)
                    st.rerun()
        
        st.markdown("<hr style='margin: 16px 0;'>", unsafe_allow_html=True)
        if st.button("🗑️ Clear All History", use_container_width=True):
            try:
                with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                    json.dump([], f)
                st.success("History cleared!")
                st.rerun()
            except Exception as e:
                st.error(f"Could not clear history: {e}")
    else:
        st.info("📭 No searches yet.\n\nSearched medications will appear here.")


# ----------------- MAIN CONTENT: HERO -----------------
st.markdown("""
<div class="hero-wrapper">
    <div class="hero-title">💊 TREMENDIX</div>
    <div class="hero-subtitle">
        AI-Powered Medication Information Translator & Safety Checker. Translate complex drug labels into simple language and verify FDA recalls in real time.
    </div>
    <div class="badge-pill-container">
        <span class="badge-pill">🏛️ Official openFDA API</span>
        <span class="badge-pill">🤖 Llama-3.2 AI Translation</span>
        <span class="badge-pill">🛡️ Live Recall Verification</span>
        <span class="badge-pill">⚡ Real-Time</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- QUICK SUGGESTIONS -----------------
st.markdown("<p style='font-size: 0.9rem; font-weight: 600; color: #6b7280; margin-bottom: 6px;'>Quick Select Suggestions:</p>", unsafe_allow_html=True)
quick_cols = st.columns(5)
suggestions = ["Ibuprofen", "Paracetamol", "Amoxicillin", "Metformin", "Aspirin"]

for i, drug in enumerate(suggestions):
    with quick_cols[i]:
        if st.button(f"💊 {drug}", key=f"quick_{drug}", use_container_width=True):
            st.session_state["search_input"] = drug
            st.rerun()

# ----------------- SEARCH FORM (SUPPORTS ENTER KEY) -----------------
current_val = st.session_state.get("search_input", "")

with st.form(key="search_form", clear_on_submit=False):
    search_col1, search_col2 = st.columns([5, 1])
    with search_col1:
        medicine_name = st.text_input(
            "Medication Name",
            value=current_val,
            placeholder="Type a medication name (e.g., Tylenol, Paracetamol, Advil)...",
            label_visibility="collapsed"
        )
    with search_col2:
        search_submitted = st.form_submit_button("🔍 Search", use_container_width=True)

# Clear single-use session state if submitted
if "search_input" in st.session_state and search_submitted:
    del st.session_state["search_input"]

# ----------------- SEARCH PROCESSING -----------------
if search_submitted:
    if not medicine_name or medicine_name.strip() == "":
        st.warning("⚠️ Please enter a medication name.")
    else:
        cleaned_name = medicine_name.strip()
        
        with st.spinner(f"🔍 Fetching official FDA details & translating for {cleaned_name}..."):
            try:
                # 1. FDA Information
                result = fda_client.fetch_drug_info(cleaned_name)
                fda_data = result["extracted"]

                # 2. Recall status
                recall_result = recall_checker.check_recall(cleaned_name)

                # 3. AI Translation
                medical_text = f"""
                Medication: {cleaned_name}

                Uses:
                {fda_data.get("usage", "No usage information available.")}

                Warnings:
                {fda_data.get("warnings", "No warnings available.")}

                Side Effects:
                {fda_data.get("side_effects", "No side effects available.")}

                Dosage:
                {fda_data.get("instructions", "No dosage information available.")}
                """

                explanation = translator.translate(medical_text)

                # 4. Save to history
                save_search(cleaned_name)

                st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)
                
                # Title and Verified Badge
                title_col, status_col = st.columns([3, 2])
                with title_col:
                    st.markdown(f"## 💊 {cleaned_name.title()}")
                
                # Recall status banner
                if recall_result.get("recalled"):
                    st.markdown(f"""
                    <div class="recall-alert-card">
                        <h4 style="margin: 0 0 8px 0; color: #b91c1c;">🚨 FDA RECALL ALERT FOUND</h4>
                        <p style="margin: 4px 0;"><strong>Product:</strong> {recall_result.get('product', 'N/A')}</p>
                        <p style="margin: 4px 0;"><strong>Reason:</strong> {recall_result.get('reason', 'N/A')}</p>
                        <p style="margin: 4px 0;"><strong>Recalling Firm:</strong> {recall_result.get('company', 'N/A')}</p>
                        <p style="margin: 4px 0;"><strong>Report Date:</strong> {recall_result.get('date', 'N/A')}</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="recall-safe-card">
                        <span>🛡️</span>
                        <span>{recall_result.get('message', 'No active FDA recall records found for this medication.')}</span>
                    </div>
                    """, unsafe_allow_html=True)

                # Featured: AI Simplified Explanation Box
                st.markdown(f"""
                <div class="ai-box">
                    <div class="ai-box-title">
                        <span>🤖</span>
                        <span>AI Patient Explanation (Plain English)</span>
                    </div>
                    <div class="ai-box-content">
                        {explanation}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Organized Tabs for Detailed FDA Information
                tab1, tab2, tab3, tab4 = st.tabs([
                    "🩺 Uses & Indications",
                    "💊 Dosage & Instructions",
                    "⚠️ Warnings & Precautions",
                    "⚡ Side Effects"
                ])

                with tab1:
                    st.markdown("#### 🩺 What is this medication used for?")
                    usage_info = fda_data.get("usage", "No usage information available.")
                    st.info(usage_info if usage_info else "No usage information available.")

                with tab2:
                    st.markdown("#### 💊 How should this medication be taken?")
                    dosage_info = fda_data.get("instructions", "No dosage instructions available.")
                    st.warning(dosage_info if dosage_info else "No dosage instructions available.")

                with tab3:
                    st.markdown("#### ⚠️ Important Warnings & Cautions")
                    warnings_info = fda_data.get("warnings", "No specific warnings listed.")
                    st.error(warnings_info if warnings_info else "No specific warnings listed.")

                with tab4:
                    st.markdown("#### ⚡ Possible Side Effects")
                    side_effects_info = fda_data.get("side_effects", "No side effects listed.")
                    st.write(side_effects_info if side_effects_info else "No side effects listed.")

            except LookupError as e:
                st.error(f"❌ {str(e)}")
                st.info("💡 Tip: Try searching for the generic or active ingredient name (e.g., 'Acetaminophen' instead of local trade names).")
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")
                st.info("💡 Please try again later or check your internet connection.")

# ----------------- FOOTER -----------------
st.markdown("<hr style='margin-top: 40px; margin-bottom: 20px;'>", unsafe_allow_html=True)
footer_col1, footer_col2 = st.columns([3, 1])

with footer_col1:
    st.caption(
        "⚕️ **Medical Disclaimer:** This tool provides automated information from the FDA and AI-generated summaries for educational purposes only. It is not medical advice. Always consult a licensed healthcare professional regarding medications."
    )

with footer_col2:
    st.caption("**TREMENDIX** | NCAIR Cohort 36 Group 1")
