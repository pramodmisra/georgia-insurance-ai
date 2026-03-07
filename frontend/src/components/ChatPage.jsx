import { useState, useEffect } from "react";
import { v4 as uuidv4 } from "uuid";
import ChatInterface from "./ChatInterface";
import QuickCheckFlow from "./QuickCheckFlow";
import LeadCaptureModal from "./LeadCaptureModal";
import TrustBar from "./TrustBar";
import { motion, AnimatePresence } from "framer-motion";

export default function ChatPage() {
  const [sessionId] = useState(() => uuidv4());
  const [phase, setPhase] = useState("quick_check"); // quick_check | chat
  const [context, setContext] = useState({});
  const [showLeadModal, setShowLeadModal] = useState(false);
  const [leadData, setLeadData] = useState(null);
  const [initialMessage, setInitialMessage] = useState("");

  const handleQuickCheckComplete = ({ message, context: ctx }) => {
    setContext(ctx);
    setInitialMessage(message);
    setPhase("chat");
  };

  const handleLeadCapture = (data) => {
    setLeadData(data);
    setShowLeadModal(true);
  };

  return (
    <div className="app-shell">
      {/* Header */}
      <header className="app-header">
        <div className="header-inner">
          <div className="brand">
            <div className="brand-icon">
              <svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M16 3L28 9V17C28 23.627 22.627 29.373 16 31C9.373 29.373 4 23.627 4 17V9L16 3Z" fill="#1B4B82" />
                <path d="M16 8L24 12V17C24 21.418 20.418 25.314 16 26.8C11.582 25.314 8 21.418 8 17V12L16 8Z" fill="#E8A020" opacity="0.9" />
                <path d="M13 17L15 19L19 15" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            </div>
            <div>
              <span className="brand-name">Gia</span>
              <span className="brand-sub">Georgia Insurance Advisor</span>
            </div>
          </div>
          <div className="header-cta">
            <span className="status-dot" />
            <span className="status-text">Available now</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content">
        <AnimatePresence mode="wait">
          {phase === "quick_check" ? (
            <motion.div
              key="quick_check"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.4 }}
            >
              <QuickCheckFlow onComplete={handleQuickCheckComplete} />
            </motion.div>
          ) : (
            <motion.div
              key="chat"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4 }}
              className="chat-wrapper"
            >
              <ChatInterface
                sessionId={sessionId}
                context={context}
                initialMessage={initialMessage}
                onLeadCapture={handleLeadCapture}
              />
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      {/* Trust Bar */}
      <TrustBar />

      {/* Footer disclaimer */}
      <footer className="app-footer">
        <p>
          This tool provides general information only and is not a licensed insurance agent.
          Coverage availability and pricing vary by carrier and individual circumstances.
          Contact a licensed agent before purchasing.{" "}
          <a href="/privacy">Privacy Policy</a>
        </p>
      </footer>

      {/* Lead Capture Modal */}
      <AnimatePresence>
        {showLeadModal && (
          <LeadCaptureModal
            sessionId={sessionId}
            leadData={leadData}
            context={context}
            onClose={() => setShowLeadModal(false)}
          />
        )}
      </AnimatePresence>
    </div>
  );
}
