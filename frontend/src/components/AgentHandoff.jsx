import { motion } from "framer-motion";

export default function AgentHandoff({ onRequestAgent }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="agent-handoff"
    >
      <div className="handoff-inner">
        <div className="handoff-text">
          <strong>Ready for accurate quotes?</strong>
          <span>A licensed Georgia agent can give you real numbers in minutes.</span>
        </div>
        <button onClick={onRequestAgent} className="handoff-btn">
          Talk to an Agent
        </button>
      </div>
    </motion.div>
  );
}
