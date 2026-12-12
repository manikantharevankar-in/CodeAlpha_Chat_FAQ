const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatBox = document.getElementById("chat-box");
const newChatButton = document.getElementById("new-chat-btn");
const suggestions = document.getElementById("suggestions");
const sendButton = document.getElementById("send-btn");

const welcomeMessage =
    "Hey! 👋 Welcome to FAQBot.\nYour questions, our intelligent answers. ✨";

let isSending = false;

// Add chat message
function addMessage(message, sender) {
    const messageDiv = document.createElement("div");

    messageDiv.className = `message ${sender}`;
    messageDiv.textContent = message;

    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Show typing animation
function showTyping() {
    removeTyping();

    const typingDiv = document.createElement("div");

    typingDiv.className = "typing";
    typingDiv.id = "typing-indicator";

    typingDiv.innerHTML = `
        <span></span>
        <span></span>
        <span></span>
    `;

    chatBox.appendChild(typingDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Remove typing animation
function removeTyping() {
    const typing = document.getElementById("typing-indicator");

    if (typing) {
        typing.remove();
    }
}

// Send message to Flask
async function sendMessage(message) {

    message = message.trim();

    if (!message || isSending) {
        return;
    }

    isSending = true;

    addMessage(message, "user");

    userInput.value = "";
    userInput.disabled = true;
    sendButton.disabled = true;

    if (suggestions) {
        suggestions.style.display = "none";
    }

    showTyping();

    try {

        const response = await fetch("/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Server error");
        }

        await new Promise(resolve =>
            setTimeout(resolve, 600)
        );

        removeTyping();

        addMessage(
            data.answer || "Sorry, no answer received.",
            "bot"
        );

        if (data.category) {

            const info = document.createElement("small");

            info.className = "bot-info";

            info.textContent =
                `Category: ${data.category} | Confidence: ${data.confidence}`;

            chatBox.appendChild(info);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

    } catch (error) {

        removeTyping();

        console.error("Chat error:", error);

        addMessage(
            "Unable to connect to FAQBot. Please try again.",
            "bot"
        );

    } finally {

        removeTyping();

        isSending = false;

        userInput.disabled = false;
        sendButton.disabled = false;

        userInput.focus();
    }
}

// Normal text input
chatForm.addEventListener("submit", function(event) {

    event.preventDefault();

    sendMessage(userInput.value);

});

// Suggested questions
function sendSuggestion(question) {

    sendMessage(question);

}

// New Chat functionality
newChatButton.addEventListener("click", function() {

    if (isSending) {
        return;
    }

    chatBox.innerHTML = "";

    addMessage(welcomeMessage, "bot");

    userInput.value = "";
    userInput.disabled = false;
    sendButton.disabled = false;

    suggestions.style.display = "flex";

    userInput.focus();

});