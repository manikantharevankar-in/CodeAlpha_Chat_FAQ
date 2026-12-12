import json
import re
import nltk

from flask import Flask, render_template, request, jsonify
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# Download NLTK resources
for resource in ["punkt", "punkt_tab", "stopwords"]:
    nltk.download(resource, quiet=True)

# Load FAQ database
with open("faqs.json", "r", encoding="utf-8") as file:
    faqs = json.load(file)

stop_words = set(stopwords.words("english"))


# Text preprocessing
def preprocess(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)

    tokens = word_tokenize(text)

    tokens = [
        word for word in tokens
        if word not in stop_words
    ]

    return " ".join(tokens)


# Prepare FAQ questions
questions = [faq["question"] for faq in faqs]

processed_questions = [
    preprocess(question) for question in questions
]

# TF-IDF vectorization
vectorizer = TfidfVectorizer()
faq_vectors = vectorizer.fit_transform(processed_questions)


# Chatbot response function
def get_response(user_question):

    original = user_question.strip()
    normalized = re.sub(r"[^\w\s]", "", original.lower()).strip()

    if not normalized:
        return {
            "answer": "Please enter a question.",
            "category": "General",
            "confidence": 0
        }

    # Greeting responses
    greetings = {
        "hi", "hello", "hey", "hii",
        "good morning", "good afternoon",
        "good evening"
    }

    if normalized in greetings:
        return {
            "answer": "Hello! Welcome to FAQBot. How can I help you today?",
            "category": "Greeting",
            "confidence": 1.0
        }

    # Common conversational responses
    if normalized in {"how are you", "how are you doing"}:
        return {
            "answer": "I'm doing great! Thanks for asking. What would you like to know?",
            "category": "Conversation",
            "confidence": 1.0
        }

    if normalized in {"who are you", "what is your name"}:
        return {
            "answer": "I'm FAQBot, an intelligent FAQ assistant. I can help with education, technology, banking, shopping, careers and travel.",
            "category": "Introduction",
            "confidence": 1.0
        }

    if "thank" in normalized:
        return {
            "answer": "You're welcome! Feel free to ask me another question.",
            "category": "Conversation",
            "confidence": 1.0
        }

    if normalized in {"bye", "goodbye", "see you"}:
        return {
            "answer": "Goodbye! Thanks for chatting with FAQBot. Have a great day!",
            "category": "Conversation",
            "confidence": 1.0
        }

    # NLP similarity matching
    processed_input = preprocess(original)

    if not processed_input.strip():
        return {
            "answer": "Could you please rephrase your question?",
            "category": "General",
            "confidence": 0
        }

    input_vector = vectorizer.transform([processed_input])

    similarities = cosine_similarity(
        input_vector,
        faq_vectors
    )

    best_match = similarities.argmax()
    confidence = float(similarities[0][best_match])

    # Unknown question handling
    if confidence < 0.15:
        return {
            "answer": "Sorry, I couldn't find a matching answer in my FAQ database. Try asking about education, technology, banking, shopping, careers or travel.",
            "category": "Fallback",
            "confidence": round(confidence, 3)
        }

    return {
        "answer": faqs[best_match]["answer"],
        "category": faqs[best_match]["category"],
        "confidence": round(confidence, 3)
    }


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Chat API
@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True)

    if not data or not isinstance(data.get("message"), str):
        return jsonify({"error": "Invalid request"}), 400

    user_message = data["message"].strip()

    if not user_message or len(user_message) > 500:
        return jsonify({
            "error": "Please enter a question up to 500 characters."
        }), 400

    response = get_response(user_message)

    return jsonify(response)


if __name__ == "__main__":
    app.run(debug=True)