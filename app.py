import streamlit as st
from rag_chatbot import rag_chat

# Page Configuration
st.set_page_config(
    page_title="Zepto AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# CSS Styling
st.markdown("""
<style>

section[data-testid="stSidebar"] {
    width: 320px !important;
}

/* Sticky Header */
.header-box {
    position: sticky;
    top: 0;
    z-index: 1000;

    background: linear-gradient(90deg,#7c3aed,#4f46e5);
    padding: 12px 20px;
    border-radius: 12px;
    color: white;
    margin-bottom: 15px;
}



/* User Message */
.user-bubble {
    background: #25D366;
    color: white;
    padding: 12px;
    border-radius: 15px 15px 0px 15px;
    max-width: 70%;
    margin-left: auto;
    margin-top: 10px;
    margin-bottom: 10px;
    word-wrap: break-word;
}

/* Bot Message */
.bot-bubble {
    background: #2D3748;
    color: white;
    padding: 12px;
    border-radius: 15px 15px 15px 0px;
    max-width: 85%;
    margin-top: 10px;
    margin-bottom: 10px;
    word-wrap: break-word;
}

</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="header-box">
    <h2 style="margin-bottom:5px;">🤖 Zepto AI Assistant</h2>
    <div>Quick Commerce Support</div>
    <div>🟢 Online</div>
</div>
""", unsafe_allow_html=True)

# Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:

    st.header("⚡ Quick Actions")

    faq_questions = [
        "📍 How can I track my order?",
        "⏱️ What is the delivery time?",
        "❌ How do I cancel my order?",
        "💳 What payment methods are accepted?",
        "💰 What is the refund policy?",
        "🔄 What is the return policy?",
        "🎁 How do I apply a coupon?",
        "📞 How do I contact customer support?",
        "🔒 What is the privacy policy?"
    ]

    for question in faq_questions:

        if st.button(question, use_container_width=True):

            clean_question = question[2:].strip()

            st.session_state.messages.append({
                "role": "user",
                "content": clean_question
            })

            with st.spinner("Generating response..."):
                answer = rag_chat(clean_question)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()

    st.markdown("---")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Welcome Message
if len(st.session_state.messages) == 0:
    st.info(
        "👋 Welcome to Zepto AI Assistant! Ask me anything about orders, delivery, payments, products, offers, and customer support."
    )

# Chat Title
st.markdown("## 💬 Chat")


# Chat Messages
for message in st.session_state.messages:

    if message["role"] == "user":

        st.markdown(
            f"""
            <div class="user-bubble">
                👤 {message["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="bot-bubble">
                🤖 {message["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )



# Chat Input
if prompt := st.chat_input(
    "Ask about orders, payments, returns, delivery..."
):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.spinner("Generating response..."):
        answer = rag_chat(prompt)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()