import { useState, useRef, useEffect } from "react";
import {
  Bot,
  Send,
  Plus,
  User,
  Sparkles,
  LoaderCircle,
  MessageSquare,
} from "lucide-react";

import "./Chat.css";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const CHAT_API_URL = `${API_BASE_URL}/api/chat/`;

const welcomeMessage = {
  role: "assistant",
  content: "Hello! I'm your AI assistant. Ask me anything, and I'll do my best to help.",
};

function Chat() {
  const [messages, setMessages] = useState([welcomeMessage]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Scroll to the latest message whenever the conversation changes.
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  // Send the user's message and conversation history to FastAPI.
  const handleSend = async () => {
    const trimmedInput = input.trim();

    if (!trimmedInput || loading) return;

    const userMessage = {
      role: "user",
      content: trimmedInput,
    };

    const updatedMessages = [...messages, userMessage];

    setMessages(updatedMessages);
    setInput("");
    setError("");
    setLoading(true);

    try {
      const response = await fetch(CHAT_API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          messages: updatedMessages,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to get a response from the AI."
        );
      }

      if (!data.reply) {
        throw new Error("The AI returned an empty response.");
      }

      setMessages((previousMessages) => [
        ...previousMessages,
        {
          role: "assistant",
          content: data.reply,
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  // Start a fresh conversation.
  const handleNewChat = () => {
    setMessages([welcomeMessage]);
    setInput("");
    setError("");
    inputRef.current?.focus();
  };

  // Send the message when Enter is pressed.
  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-page">
      <div className="chat-topbar">
        <div className="chat-title">
          <div className="chat-title-icon">
            <Sparkles size={20} />
          </div>

          <div>
            <h2>AI Assistant</h2>
            <p>Powered by OpenAI</p>
          </div>
        </div>

        <button className="new-chat-button" onClick={handleNewChat}>
          <Plus size={17} />
          New Chat
        </button>
      </div>

      <div className="chat-conversation">
        {messages.length === 1 && (
          <div className="chat-welcome">
            <div className="chat-welcome-icon">
              <Sparkles size={30} />
            </div>

            <h2>How can I help you today?</h2>

            <p>
              Ask questions, understand concepts, write code, or explore ideas.
            </p>

            <div className="suggestion-list">
              <button
                onClick={() =>
                  setInput("Explain how Large Language Models work.")
                }
              >
                Explain how LLMs work
              </button>

              <button
                onClick={() =>
                  setInput("Help me understand Python programming.")
                }
              >
                Help me with Python
              </button>

              <button
                onClick={() =>
                  setInput("Give me some ideas for AI projects.")
                }
              >
                Suggest AI project ideas
              </button>
            </div>
          </div>
        )}

        <div className="message-list">
          {messages.map((message, index) => (
            <div
              className={`chat-message ${message.role}`}
              key={`${index}-${message.role}`}
            >
              <div className="message-avatar">
                {message.role === "assistant" ? (
                  <Bot size={19} />
                ) : (
                  <User size={19} />
                )}
              </div>

              <div className="message-content">
                <span className="message-author">
                  {message.role === "assistant" ? "AI Assistant" : "You"}
                </span>

                <p>{message.content}</p>
              </div>
            </div>
          ))}

          {loading && (
            <div className="chat-message assistant">
              <div className="message-avatar">
                <Bot size={19} />
              </div>

              <div className="message-content">
                <span className="message-author">AI Assistant</span>

                <div className="typing-indicator">
                  <LoaderCircle size={17} className="typing-spinner" />
                  Thinking...
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {error && (
        <div className="chat-error">
          {error}
        </div>
      )}

      <div className="chat-input-area">
        <div className="chat-input-box">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Message AI Assistant..."
            rows={1}
            disabled={loading}
          />

          <button
            className="send-button"
            onClick={handleSend}
            disabled={!input.trim() || loading}
            title="Send message"
          >
            <Send size={19} />
          </button>
        </div>

        <p className="chat-disclaimer">
          AI can make mistakes. Verify important information.
          Press Enter to send, Shift + Enter for a new line.
        </p>
      </div>
    </div>
  );
}

export default Chat;
