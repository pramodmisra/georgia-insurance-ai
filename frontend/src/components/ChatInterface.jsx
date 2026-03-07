import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import CoverageScoreCard from "./CoverageScoreCard";
import AgentHandoff from "./AgentHandoff";
import FileUpload from "./FileUpload";
import api from "../utils/api";

const TypingIndicator = () => (
  <div className="typing-indicator">
    <span /><span /><span />
  </div>
);

const Message = ({ msg }) => {
  if (msg.role === "system_card") {
    return <CoverageScoreCard data={msg.data} />;
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`message-bubble ${msg.role === "user" ? "bubble-user" : "bubble-gia"}`}
    >
      {msg.role === "assistant" && (
        <div className="gia-avatar">G</div>
      )}
      <div className={`bubble-content ${msg.role}`}>
        <div
          className="bubble-text"
          dangerouslySetInnerHTML={{ __html: formatMessage(msg.content) }}
        />
        {msg.role === "assistant" && (
          <span className="bubble-tag">Gia · AI Advisor</span>
        )}
      </div>
    </motion.div>
  );
};

function formatMessage(text) {
  if (!text) return "";
  return text
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\n/g, "<br/>")
    .replace(/•/g, "·");
}

export default function ChatInterface({
  sessionId,
  context,
  initialMessage,
  onLeadCapture,
}) {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [showHandoff, setShowHandoff] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [showUpload, setShowUpload] = useState(false);
  const bottomRef = useRef(null);
  const inputRef = useRef(null);
  const eventSourceRef = useRef(null);

  // Handle file uploads
  const handleFileUploaded = (file) => {
    setUploadedFiles((prev) => [...prev, file]);
  };

  const handleFileRemoved = (fileId) => {
    setUploadedFiles((prev) => prev.filter((f) => f.file_id !== fileId));
  };

  // Build context with uploaded files
  const getContextWithFiles = () => {
    return {
      ...context,
      uploaded_files: uploadedFiles.map((f) => ({
        file_id: f.file_id,
        filename: f.filename,
        file_type: f.file_type,
      })),
    };
  };

  // Send initial message automatically
  useEffect(() => {
    if (initialMessage) {
      sendMessage(initialMessage);
    }
  }, []);

  // Auto-scroll
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const getConversationHistory = () =>
    messages
      .filter((m) => m.role === "user" || m.role === "assistant")
      .map((m) => ({ role: m.role, content: m.content }));

  const sendMessage = async (text) => {
    if (!text.trim() || isStreaming) return;

    const userMsg = { role: "user", content: text, id: Date.now() };
    setMessages((prev) => [...prev, userMsg]);
    setInputText("");
    setIsStreaming(true);

    // Placeholder for streaming response
    const placeholderId = Date.now() + 1;
    setMessages((prev) => [
      ...prev,
      { role: "assistant", content: "", id: placeholderId, streaming: true },
    ]);

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          message: text,
          context: getContextWithFiles(),
          conversation_history: getConversationHistory(),
        }),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullText = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split("\n");

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const data = line.slice(6).trim();
          if (!data) continue;

          try {
            const event = JSON.parse(data);

            if (event.type === "text") {
              fullText += event.content;
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === placeholderId
                    ? { ...m, content: fullText, streaming: true }
                    : m
                )
              );
            } else if (event.type === "lead_capture") {
              onLeadCapture(event.data);
            } else if (event.type === "tool_call") {
              // Could show tool call indicator in UI
              if (event.tool === "calculate_coverage_score") {
                // Score card will be injected when tool result comes back
              }
            } else if (event.type === "done") {
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === placeholderId
                    ? { ...m, content: event.full_text || fullText, streaming: false }
                    : m
                )
              );
              // Show agent handoff after 3+ exchanges
              const userMsgCount = messages.filter((m) => m.role === "user").length;
              if (userMsgCount >= 2) setShowHandoff(true);
            } else if (event.type === "error") {
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === placeholderId
                    ? { ...m, content: "Sorry, I ran into an issue. Please try again.", streaming: false }
                    : m
                )
              );
            }
          } catch {
            // Ignore parse errors on partial chunks
          }
        }
      }
    } catch (err) {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === placeholderId
            ? { ...m, content: "Connection issue. Please refresh and try again.", streaming: false }
            : m
        )
      );
    } finally {
      setIsStreaming(false);
      inputRef.current?.focus();
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage(inputText);
  };

  const QUICK_REPLIES = [
    "What's my coverage missing?",
    "Am I paying too much?",
    "How do I file a claim?",
    "Do I need umbrella coverage?",
  ];

  return (
    <div className="chat-container">
      {/* Chat header */}
      <div className="chat-header">
        <div className="gia-status">
          <div className="gia-avatar-lg">G</div>
          <div>
            <strong>Gia</strong>
            <span className="gia-tagline">Georgia Insurance Advisor · AI-Powered</span>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="messages-area">
        {messages.length === 0 && (
          <div className="empty-state">
            <p>Analyzing your situation...</p>
          </div>
        )}

        {messages.map((msg) => (
          <Message key={msg.id} msg={msg} />
        ))}

        {isStreaming && messages[messages.length - 1]?.streaming &&
          messages[messages.length - 1]?.content === "" && (
            <div className="message-bubble bubble-gia">
              <div className="gia-avatar">G</div>
              <TypingIndicator />
            </div>
          )}

        <div ref={bottomRef} />
      </div>

      {/* Quick replies */}
      <AnimatePresence>
        {!isStreaming && messages.length > 0 && messages.length < 4 && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="quick-replies"
          >
            {QUICK_REPLIES.map((reply) => (
              <button
                key={reply}
                onClick={() => sendMessage(reply)}
                className="quick-reply-btn"
              >
                {reply}
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Agent handoff */}
      {showHandoff && !isStreaming && (
        <AgentHandoff onRequestAgent={() => onLeadCapture({ trigger_reason: "User requested agent", coverage_interest: [context.coverage_type || "auto"], urgency: "medium", conversation_summary: "User engaged with Gia and requested to speak with an agent" })} />
      )}

      {/* Uploaded files context */}
      {uploadedFiles.length > 0 && (
        <div className="chat-files-context">
          <div className="chat-files-label">Attached files</div>
          <div className="chat-files-list">
            {uploadedFiles.map((file) => (
              <span key={file.file_id} className="chat-file-chip">
                {file.file_type === "image" ? (
                  <svg viewBox="0 0 24 24" fill="none">
                    <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" strokeWidth="2" />
                    <circle cx="8.5" cy="8.5" r="1.5" fill="currentColor" />
                    <path d="M21 15L16 10L5 21" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                  </svg>
                ) : (
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M14 2H6C5.46957 2 4.96086 2.21071 4.58579 2.58579C4.21071 2.96086 4 3.46957 4 4V20C4 20.5304 4.21071 21.0391 4.58579 21.4142C4.96086 21.7893 5.46957 22 6 22H18C18.5304 22 19.0391 21.7893 19.4142 21.4142C19.7893 21.0391 20 20.5304 20 20V8L14 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                    <path d="M14 2V8H20" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                )}
                {file.filename.length > 20
                  ? file.filename.slice(0, 18) + "..."
                  : file.filename}
                <button
                  type="button"
                  className="chat-file-remove"
                  onClick={() => handleFileRemoved(file.file_id)}
                >
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M18 6L6 18M6 6L18 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                  </svg>
                </button>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Upload area (collapsible) */}
      <AnimatePresence>
        {showUpload && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            style={{ overflow: "hidden", padding: "0 16px" }}
          >
            <div style={{ padding: "12px 0" }}>
              <FileUpload
                sessionId={sessionId}
                onFileUploaded={handleFileUploaded}
                onFileRemoved={handleFileRemoved}
              />
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Input area */}
      <form onSubmit={handleSubmit} className="input-area">
        <button
          type="button"
          className="upload-trigger"
          onClick={() => setShowUpload((prev) => !prev)}
          title="Upload policy or damage photos"
        >
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M17 8L12 3L7 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M12 3V15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
        <input
          ref={inputRef}
          type="text"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder={uploadedFiles.length > 0 ? "Ask about your uploaded files..." : "Ask Gia anything about your insurance..."}
          disabled={isStreaming}
          className="chat-input"
        />
        <button
          type="submit"
          disabled={!inputText.trim() || isStreaming}
          className="send-button"
        >
          <svg viewBox="0 0 24 24" fill="none" className="send-icon">
            <path d="M22 2L11 13M22 2L15 22L11 13M22 2L2 9L11 13" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
      </form>
    </div>
  );
}
