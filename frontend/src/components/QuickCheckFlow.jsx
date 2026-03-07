import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

const STEPS = [
  {
    id: "coverage_type",
    question: "What brings you here today?",
    subtitle: "Pick what's on your mind — you can always ask about others later",
    options: [
      { value: "rate_shock", label: "My rate went up", icon: "📈", context: "auto" },
      { value: "coverage_check", label: "Check my coverage", icon: "🔍", context: null },
      { value: "shopping", label: "I'm shopping for insurance", icon: "🛒", context: null },
      { value: "claims_help", label: "I need claims help", icon: "🚗", context: null },
    ],
  },
  {
    id: "what_type",
    question: "Which type of insurance?",
    subtitle: "We can help with all of them — start with your biggest concern",
    options: [
      { value: "auto", label: "Auto / Car", icon: "🚗" },
      { value: "home", label: "Home / Renters", icon: "🏠" },
      { value: "both", label: "Both auto & home", icon: "🏡" },
      { value: "umbrella", label: "Personal liability", icon: "☂️" },
    ],
  },
  {
    id: "zip_code",
    question: "What's your Georgia ZIP code?",
    subtitle: "Coverage requirements and rates vary by area",
    type: "text_input",
    placeholder: "e.g. 30301",
    validation: (v) => /^\d{5}$/.test(v) && v.startsWith("3"),
    validationError: "Please enter a valid Georgia ZIP code",
  },
];

const MESSAGE_TEMPLATES = {
  rate_shock: (type, zip) => `My ${type === "home" ? "homeowners" : "car"} insurance just went up significantly and I want to understand why and if I'm paying too much. I'm in ZIP code ${zip}.`,
  coverage_check: (type, zip) => `I want to check if I have the right ${type === "both" ? "auto and home" : type} insurance coverage and see if there are any gaps. I'm in ZIP ${zip}.`,
  shopping: (type, zip) => `I'm shopping for ${type === "both" ? "auto and homeowners" : type} insurance in Georgia. I'm in ZIP ${zip} and want to understand my options.`,
  claims_help: (type, zip) => `I need help understanding the claims process for my ${type === "auto" ? "auto" : type} insurance. I'm in Georgia, ZIP ${zip}.`,
};

export default function QuickCheckFlow({ onComplete }) {
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState({});
  const [zipInput, setZipInput] = useState("");
  const [zipError, setZipError] = useState("");

  const currentStep = STEPS[step];

  const handleOptionSelect = (value) => {
    const newAnswers = { ...answers, [currentStep.id]: value };
    setAnswers(newAnswers);

    if (currentStep.context) {
      newAnswers.what_type = currentStep.context;
    }

    if (step < STEPS.length - 1) {
      // Skip type step if already set
      if (step === 0 && currentStep.context) {
        setStep(step + 2);
      } else {
        setStep(step + 1);
      }
    }
  };

  const handleZipSubmit = () => {
    const validation = STEPS[2].validation(zipInput);
    if (!validation) {
      setZipError(STEPS[2].validationError);
      return;
    }
    setZipError("");
    const finalAnswers = { ...answers, zip_code: zipInput };
    const triggerType = finalAnswers.coverage_type || "coverage_check";
    const coverageType = finalAnswers.what_type || "auto";
    const message = MESSAGE_TEMPLATES[triggerType]?.(coverageType, zipInput) ||
      `I need help with my ${coverageType} insurance in Georgia ZIP ${zipInput}.`;

    onComplete({
      message,
      context: {
        coverage_type: coverageType,
        zip_code: zipInput,
        trigger: triggerType,
      },
    });
  };

  return (
    <div className="quickcheck-container">
      {/* Hero */}
      <div className="quickcheck-hero">
        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="hero-title"
        >
          Are you paying too much —
          <br />
          <span className="hero-accent">or missing coverage you need?</span>
        </motion.h1>
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="hero-sub"
        >
          Find out in 3 minutes. Free, no commitment.
        </motion.p>
      </div>

      {/* Step Card */}
      <AnimatePresence mode="wait">
        <motion.div
          key={step}
          initial={{ opacity: 0, x: 30 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -30 }}
          transition={{ duration: 0.3 }}
          className="quickcheck-card"
        >
          {/* Progress dots */}
          <div className="progress-dots">
            {STEPS.map((_, i) => (
              <div
                key={i}
                className={`dot ${i === step ? "dot-active" : i < step ? "dot-done" : ""}`}
              />
            ))}
          </div>

          <h2 className="step-question">{currentStep.question}</h2>
          <p className="step-subtitle">{currentStep.subtitle}</p>

          {currentStep.type === "text_input" ? (
            <div className="zip-input-group">
              <input
                type="text"
                value={zipInput}
                onChange={(e) => {
                  setZipInput(e.target.value.replace(/\D/g, "").slice(0, 5));
                  setZipError("");
                }}
                placeholder={currentStep.placeholder}
                className={`zip-input ${zipError ? "zip-input-error" : ""}`}
                onKeyDown={(e) => e.key === "Enter" && handleZipSubmit()}
                autoFocus
                maxLength={5}
              />
              {zipError && <p className="zip-error">{zipError}</p>}
              <button
                onClick={handleZipSubmit}
                disabled={zipInput.length < 5}
                className="start-button"
              >
                Start My Free Check
                <svg className="btn-arrow" viewBox="0 0 24 24" fill="none">
                  <path d="M5 12H19M13 6L19 12L13 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                </svg>
              </button>
            </div>
          ) : (
            <div className="options-grid">
              {currentStep.options.map((opt) => (
                <button
                  key={opt.value}
                  onClick={() => handleOptionSelect(opt.value)}
                  className="option-card"
                >
                  <span className="option-icon">{opt.icon}</span>
                  <span className="option-label">{opt.label}</span>
                </button>
              ))}
            </div>
          )}
        </motion.div>
      </AnimatePresence>

      {/* Social proof */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
        className="social-proof"
      >
        <div className="proof-item">
          <strong>2,400+</strong>
          <span>GA residents helped this month</span>
        </div>
        <div className="proof-divider" />
        <div className="proof-item">
          <strong>avg. $340</strong>
          <span>annual savings identified</span>
        </div>
        <div className="proof-divider" />
        <div className="proof-item">
          <strong>3 min</strong>
          <span>average check time</span>
        </div>
      </motion.div>
    </div>
  );
}
