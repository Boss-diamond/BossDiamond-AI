const chatWindow = document.getElementById("chat-window");
const messageInput = document.getElementById("message-input");
const fileInput = document.getElementById("file-upload");
const sendButton = document.getElementById("send-button");

sendButton.addEventListener("click", sendMessage);
messageInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendMessage();
});

function appendMessage(sender, text) {
    const msgDiv = document.createElement("div");
    msgDiv.classList.add("message", sender, "p-2", "rounded", "max-w-[75%]");

    if (sender === "user") {
        msgDiv.classList.add("self-end", "bg-blue-500", "text-white");
    } else {
        msgDiv.classList.add("self-start", "bg-gray-200");
    }

    msgDiv.innerText = text;
    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function sendMessage() {
    const formData = new FormData();
    formData.append("message", messageInput.value);
    if (fileInput.files.length > 0) {
        formData.append("file", fileInput.files[0]);
    }

    if (!messageInput.value && fileInput.files.length === 0) return;

    // Show user message
    appendMessage("user", messageInput.value || fileInput.files[0].name);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            body: formData,
        });
        const data = await response.json();
        appendMessage("ai", data.ai);
    } catch (err) {
        appendMessage("ai", "Error: Could not get a response.");
    }

    messageInput.value = "";
    fileInput.value = "";
}
