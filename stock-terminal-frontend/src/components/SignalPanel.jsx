export default function SignalPanel({ signal, explanation = [] }) {
  const getBackground = () => {
    if (signal === "Bullish") return "#2e7d32"; // bright green
    if (signal === "Bearish") return "#c62828"; // bright red
    return "#616161"; // neutral grey
  };
  const getTextColor = () => (signal === "Neutral" ? "white" : "black");

  return (
    <div className="signal-panel">
      <h2>Technical Analysis</h2>
      <div
        className="signal-badge"
        style={{
          backgroundColor: getBackground(),
          color: getTextColor(),
          padding: "4px 8px",
          borderRadius: "4px",
          display: "inline-block",
        }}
      >
        {signal}
      </div>
      {explanation.length > 0 && (
        <ul className="signal-explanation" style={{ marginTop: "8px" }}>
          {explanation.map((line, idx) => (
            <li key={idx}>{line}</li>
          ))}
        </ul>
      )}
    </div>
    
    
  );
}