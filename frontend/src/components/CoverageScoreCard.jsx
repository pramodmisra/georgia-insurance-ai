import { motion } from "framer-motion";

const SEVERITY_COLORS = {
  critical: { bg: "#FEE2E2", text: "#991B1B", dot: "#EF4444" },
  high: { bg: "#FEF3C7", text: "#92400E", dot: "#F59E0B" },
  medium: { bg: "#E0F2FE", text: "#075985", dot: "#0EA5E9" },
  low: { bg: "#F0FDF4", text: "#166534", dot: "#22C55E" },
};

function ScoreArc({ score }) {
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const progress = (score / 100) * circumference;
  const color = score >= 70 ? "#2D7D46" : score >= 50 ? "#E8A020" : "#C0392B";

  return (
    <div className="score-arc-container">
      <svg width="130" height="75" viewBox="0 0 130 75">
        {/* Background arc */}
        <path
          d="M 10 70 A 55 55 0 0 1 120 70"
          fill="none"
          stroke="#E5E7EB"
          strokeWidth="10"
          strokeLinecap="round"
        />
        {/* Score arc */}
        <motion.path
          d="M 10 70 A 55 55 0 0 1 120 70"
          fill="none"
          stroke={color}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={`${(score / 100) * 172.5} 172.5`}
          initial={{ strokeDasharray: "0 172.5" }}
          animate={{ strokeDasharray: `${(score / 100) * 172.5} 172.5` }}
          transition={{ duration: 1.2, ease: "easeOut" }}
        />
      </svg>
      <div className="score-number" style={{ color }}>
        <motion.span
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          {score}
        </motion.span>
        <span className="score-max">/100</span>
      </div>
    </div>
  );
}

export default function CoverageScoreCard({ data }) {
  if (!data) return null;

  const { score, grade, strengths = [], gaps = [], critical_gaps = [] } = data;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="score-card"
    >
      <div className="score-card-header">
        <h3>Your Coverage Health Score</h3>
        <ScoreArc score={score} />
        <div className="grade-badge">Grade: {grade}</div>
      </div>

      {/* Gaps */}
      {gaps.length > 0 && (
        <div className="score-section">
          <h4>⚠️ Gaps Found ({gaps.length})</h4>
          <div className="gaps-list">
            {gaps.map((gap, i) => {
              const colors = SEVERITY_COLORS[gap.severity] || SEVERITY_COLORS.medium;
              return (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  className="gap-item"
                  style={{ background: colors.bg }}
                >
                  <div className="gap-dot" style={{ background: colors.dot }} />
                  <div>
                    <p className="gap-title" style={{ color: colors.text }}>{gap.gap}</p>
                    <p className="gap-action">{gap.action}</p>
                  </div>
                </motion.div>
              );
            })}
          </div>
        </div>
      )}

      {/* Strengths */}
      {strengths.length > 0 && (
        <div className="score-section">
          <h4>✅ What You Have Right</h4>
          <ul className="strengths-list">
            {strengths.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>
        </div>
      )}
    </motion.div>
  );
}
