// TrustBar.jsx
export function TrustBar() {
  return (
    <div className="trust-bar">
      <div className="trust-item">
        <span>🔒</span>
        <span>Your data is secure</span>
      </div>
      <div className="trust-divider" />
      <div className="trust-item">
        <span>🏛️</span>
        <span>Georgia Licensed Agency</span>
      </div>
      <div className="trust-divider" />
      <div className="trust-item">
        <span>✅</span>
        <span>No spam, ever</span>
      </div>
    </div>
  );
}

export default TrustBar;
