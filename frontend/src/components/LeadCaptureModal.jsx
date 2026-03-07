import { useState } from "react";
import { motion } from "framer-motion";
import api from "../utils/api";

export default function LeadCaptureModal({ sessionId, leadData, context, onClose }) {
  const [form, setForm] = useState({ name: "", email: "", phone: "" });
  const [tcpa, setTcpa] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
    setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.name || !form.email) {
      setError("Name and email are required");
      return;
    }
    if (!tcpa) {
      setError("Please agree to be contacted");
      return;
    }

    setLoading(true);
    try {
      await api.post("/api/leads", {
        session_id: sessionId,
        name: form.name,
        email: form.email,
        phone: form.phone,
        zip_code: context?.zip_code,
        coverage_interest: leadData?.coverage_interest || [context?.coverage_type || "auto"],
        trigger_reason: leadData?.trigger_reason || "Web chat inquiry",
        urgency: leadData?.urgency || "medium",
        conversation_summary: leadData?.conversation_summary || "",
        tcpa_consent: tcpa,
      });
      setSubmitted(true);
    } catch {
      setError("Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="modal-overlay"
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      <motion.div
        initial={{ scale: 0.9, y: 20 }}
        animate={{ scale: 1, y: 0 }}
        exit={{ scale: 0.9, y: 20 }}
        className="modal-card"
      >
        {submitted ? (
          <div className="modal-success">
            <div className="success-icon">✅</div>
            <h2>You're all set!</h2>
            <p>
              A licensed Georgia agent will reach out within <strong>1 business day</strong> with
              accurate quotes tailored to your situation.
            </p>
            <p className="success-sub">
              Check your email at <strong>{form.email}</strong> for confirmation.
            </p>
            <button onClick={onClose} className="modal-close-btn">
              Continue chatting with Gia
            </button>
          </div>
        ) : (
          <>
            <button onClick={onClose} className="modal-x">✕</button>
            <div className="modal-header">
              <h2>Connect with a Licensed Agent</h2>
              <p>Get accurate quotes and personalized recommendations — no commitment required.</p>
            </div>

            {leadData?.trigger_reason && (
              <div className="lead-context-badge">
                📋 {leadData.trigger_reason}
              </div>
            )}

            <form onSubmit={handleSubmit} className="lead-form">
              <div className="form-group">
                <label>Full Name *</label>
                <input
                  name="name"
                  value={form.name}
                  onChange={handleChange}
                  placeholder="Jane Smith"
                  required
                />
              </div>
              <div className="form-group">
                <label>Email Address *</label>
                <input
                  name="email"
                  type="email"
                  value={form.email}
                  onChange={handleChange}
                  placeholder="jane@email.com"
                  required
                />
              </div>
              <div className="form-group">
                <label>Phone (optional)</label>
                <input
                  name="phone"
                  type="tel"
                  value={form.phone}
                  onChange={handleChange}
                  placeholder="(404) 555-0100"
                />
              </div>

              {/* TCPA Consent — required */}
              <div className="tcpa-consent">
                <input
                  type="checkbox"
                  id="tcpa"
                  checked={tcpa}
                  onChange={(e) => { setTcpa(e.target.checked); setError(""); }}
                />
                <label htmlFor="tcpa">
                  I agree to be contacted by a licensed insurance agent via phone, email, or text
                  regarding insurance quotes. I understand this is not a purchase commitment.
                  <a href="/privacy"> Privacy Policy.</a>
                </label>
              </div>

              {error && <p className="form-error">{error}</p>}

              <button type="submit" disabled={loading} className="submit-button">
                {loading ? "Connecting..." : "Connect Me with an Agent →"}
              </button>

              <p className="form-disclaimer">
                Your information is shared only with licensed agents at Snellings Walters Insurance.
                We never sell your data.
              </p>
            </form>
          </>
        )}
      </motion.div>
    </motion.div>
  );
}
