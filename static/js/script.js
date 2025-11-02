const chatMessages = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');
const typingIndicator = document.getElementById('typingIndicator');

// Enable send on Enter key
userInput.addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

function sendQuickMessage(message) {
    userInput.value = message;
    sendMessage();
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    // Add user message to chat
    addMessage(message, 'user');
    userInput.value = '';
    sendButton.disabled = true;

    // Show typing indicator
    typingIndicator.style.display = 'block';
    scrollToBottom();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message }),
        });

        const data = await response.json();

        // Hide typing indicator
        typingIndicator.style.display = 'none';

        // ✅ Fixed key mismatch: Flask returns {"answer": "..."}
        addMessage(data.answer || 'Sorry, I could not process your request.', 'bot');

    } catch (error) {
        typingIndicator.style.display = 'none';
        addMessage('⚠️ Sorry, there was an error connecting to the server. Please try again.', 'bot');
        console.error('Error:', error);
    }

    sendButton.disabled = false;
    userInput.focus();
}

function addMessage(text, sender) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;

    if (sender === 'bot') {
        messageDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content"><p>${escapeHtml(text)}</p></div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="message-content"><p>${escapeHtml(text)}</p></div>
            <div class="message-avatar">👤</div>
        `;
    }

    chatMessages.insertBefore(messageDiv, typingIndicator);
    scrollToBottom();
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Focus on input when page loads
window.addEventListener('load', function () {
    userInput.focus();
    typingIndicator.style.display = 'none'; // Hide typing dots initially
});
