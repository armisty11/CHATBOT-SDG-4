
// ISKONNECT CHAT INTERFACE

const form = document.querySelector("#chat");
const input = document.querySelector("#message");
const messages = document.querySelector("#messages");
const status = document.querySelector("#status");
const reset = document.querySelector("#reset");
const send = document.querySelector("#send");

// STATUS INDICATOR
function setStatus(type, message = "") {
  status.replaceChildren();
  status.className = `status-${type}`;

  const dot = document.createElement("span");
  dot.className = "status-dot";

  const label = document.createElement("strong");
  const description = document.createElement("span");
  description.className = "status-message";

  if (type === "ready") {
    label.textContent = "Ready";
    description.textContent = "ISKONNECT is ready to assist you.";
  } else if (type === "working") {
    label.textContent = "Working";
    description.textContent = "ISKONNECT is preparing your response.";
  } else if (type === "error") {
    label.textContent = "Connection issue";
    description.textContent = message;
  } else {
    label.textContent = "Connecting";
    description.textContent = message || "Connecting to ISKONNECT...";
  }

  status.append(dot, label, description);
}

// DISABLE CONTROLS WHILE PROCESSING
function setBusy(busy) {
  reset.disabled = busy;
  send.disabled = busy;
  input.disabled = busy;
}

// CREATE CHAT BUBBLES
function addMessage(role, message) {
  const row = document.createElement("article");
  row.className = `message-row ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";

  const sender = document.createElement("strong");
  sender.className = "message-sender";
  sender.textContent = role === "user" ? "You" : "ISKONNECT";

  const content = document.createElement("div");
  content.className = "message-content";

  if (role === "assistant") {
    // Render Markdown and sanitize the generated HTML.
    if (window.marked && window.DOMPurify) {
      const html = window.marked.parse(message || "");
      content.innerHTML = window.DOMPurify.sanitize(html);
    } else {
      content.textContent = message;
    }
  } else {
    // Keep user messages as plain text.
    content.textContent = message;
  }

  bubble.append(sender, content);
  row.appendChild(bubble);
  messages.appendChild(row);

  // Scroll to the latest message.
  messages.scrollTop = messages.scrollHeight;
}

// API REQUEST
async function request(path, body) {
  const options = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };

  const response = await fetch(path, options);
  const result = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof result.detail === "string"
        ? result.detail
        : "Check the request and try again."
    );
  }

  return result;
}

// SEND MESSAGE
form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const message = input.value.trim();

  if (!message || send.disabled) return;

  setBusy(true);
  setStatus("working");

  try {
    const result = await request("/api/chat", { message });

    addMessage("user", message);
    addMessage("assistant", result.answer);

    input.value = "";
    setStatus("ready");

  } catch (error) {
    setStatus("error", error.message);

  } finally {
    setBusy(false);
    input.focus();
  }
});

// NEW CONVERSATION
reset.addEventListener("click", async () => {
  setBusy(true);
  setStatus("working", "Starting a new conversation...");

  try {
    await request("/api/reset", {});

    messages.replaceChildren();
    input.value = "";

    setStatus("ready");

  } catch (error) {
    setStatus("error", error.message);

  } finally {
    setBusy(false);
  }
});

// INITIAL CONNECTION
setStatus("connecting");

request("/api/session")
  .then((session) => {
    for (const message of session.messages) {
      addMessage(message.role, message.content);
    }

    if (session.configured) {
      setStatus("ready");
    } else {
      setStatus(
        "error",
        "Add your project prompt and API key to begin."
      );
    }

    setBusy(false);
  })
  .catch((error) => {
    setStatus("error", error.message + " Refresh the page to reconnect.");
    setBusy(false);
  });
