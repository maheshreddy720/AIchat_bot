import random

RESPONSES = {
    "greeting": [
        "Hello! I am your chatbot. What can I do for you today?",
        "Hi there! Ask me anything or just say hello.",
    ],
    "goodbye": [
        "Goodbye! Have a great day.",
        "See you later! If you want to chat again, just run me again.",
    ],
    "thanks": [
        "You are welcome!",
        "No problem, happy to help.",
    ],
    "weather": [
        "I can't check the weather right now, but I hope it's nice where you are.",
        "It looks like a good day for a chat!",
    ],
    "name": [
        "I am a simple chatbot built in Python.",
        "You can call me ChatBot. I'm here to answer simple questions.",
    ],
    "default": [
        "That sounds interesting. Tell me more.",
        "I am not sure how to answer that yet, but I'm learning.",
        "Let's talk about something else. What do you like?",
    ],
}

KEYWORDS = {
    "greeting": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"],
    "goodbye": ["bye", "goodbye", "see you", "later", "exit", "quit"],
    "thanks": ["thank", "thanks", "thx"],
    "weather": ["weather", "rain", "sun", "cloud", "storm"],
    "name": ["who are you", "your name", "what are you"],
}


def get_intent(message: str) -> str:
    normalized = message.lower().strip()
    for intent, keywords in KEYWORDS.items():
        for keyword in keywords:
            if keyword in normalized:
                return intent
    return "default"


def get_response(message: str) -> str:
    intent = get_intent(message)
    return random.choice(RESPONSES[intent])


def main() -> None:
    print("=== Simple Python ChatBot ===")
    print("Type 'help' for commands, and 'exit' or 'quit' to end.")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            print("Bot: Please type something so I can respond.")
            continue

        command = user_input.lower()
        if command in {"exit", "quit"}:
            print("Bot: " + random.choice(RESPONSES["goodbye"]))
            break
        if command == "help":
            print("Bot: Commands available: help, exit, quit")
            continue

        response = get_response(user_input)
        print("Bot: " + response)


if __name__ == "__main__":
    main()
