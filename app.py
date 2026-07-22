import streamlit as st
from rag_chatbot import rag_chat

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Zepto AI Assistant",
    page_icon="⚡",
    layout="wide"
)

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

.main {
    padding-top: 0.5rem;
}

/* HEADER CARD */

.header-box {
    background: linear-gradient(90deg,#7c3aed,#4f46e5);
    color: white;
    padding: 18px;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 20px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
}



/* SIDEBAR TITLE */

.quick-title {
    text-align: center;
    color: #4f46e5;
    font-weight: bold;
}

/* CHAT BUBBLE EFFECT */

.chat-bubble {
    transition: all 0.2s ease;
}

.chat-bubble:hover {
    transform: scale(1.01);
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER CARD
# =====================================================

st.markdown("""
<div class="header-box">
    <h1 style="
    margin-bottom:5px;
    font-size:42px;
    font-weight:700;
">
    ⚡ Zepto AI Assistant
</h1>

<p style="
    margin-top:0;
    font-size:18px;
    opacity:0.95;
">
    Quick Commerce Customer Support Assistant
</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# SESSION STATE
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        "<p class='quick-title'>⚡ Quick Actions</p>",
        unsafe_allow_html=True
    )

    quick_questions = [
        "How can I track my order?",
        "What is the refund policy?",
        "How do I cancel my order?",
        "What payment methods are accepted?",
        "How do I return a product?",
        "How can I contact customer support?",
        
    ]

    for question in quick_questions:

        if st.button(question, use_container_width=True):

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.spinner("🤖 Zepto AI Assistant is typing..."):
                answer = rag_chat(question)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()

    st.markdown("---")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# =====================================================
# WELCOME MESSAGE
# =====================================================

if not st.session_state.messages:

    st.info(
        """
        👋 Welcome to Zepto AI Assistant

        Ask questions related to:

        • Orders & Tracking
        • Refunds & Returns
        • Payments & UPI
        • Delivery Issues
        • Zepto Pass
        • Coupons & Offers
        • Customer Support
        """
    )


# =====================================================
# CHAT CONTAINER
# =====================================================

chat_container = st.container(height=700)

with chat_container:

    for msg in st.session_state.messages:

        content_html = msg["content"].replace("\n", "<br>")

        if msg["role"] == "user":

            col1, col2 = st.columns([1, 4])

            with col2:
                st.markdown(
                    f"""
                    <div class="chat-bubble" style="
                        background:#25D366;
                        color:white;
                        padding:12px;
                        border-radius:15px 15px 0px 15px;
                        text-align:left;
                        margin-bottom:10px;
                        width:fit-content;
                        margin-left:auto;
                        max-width:80%;
                        word-wrap:break-word;">
                        👤 {content_html}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:

            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(
                    f"""
                    <div class="chat-bubble" style="
                        background:#2D3748;
                        color:white;
                        padding:12px;
                        border-radius:15px 15px 15px 0px;
                        text-align:left;
                        margin-bottom:10px;
                        width:fit-content;
                        max-width:80%;
                        word-wrap:break-word;">
                        🤖 {content_html}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

# =====================================================
# CHAT INPUT
# =====================================================

user_query = st.chat_input("Ask Zepto Assistant...")

if user_query:

    st.session_state.messages.append({
        "role": "user",
        "content": user_query
    })

    with st.spinner("🤖 Zepto AI Assistant is typing..."):
        answer = rag_chat(user_query)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()

