export default function TimeframeSelector({ timeframe, setTimeframe }) {
  const timeframes = ["5m", "15m", "1h", "1d"];

  return (
    <div className="timeframe-container">
      {timeframes.map((tf) => (
        <button
          key={tf}
          className={timeframe === tf ? "active" : ""}
          onClick={() => setTimeframe(tf)}
        >
          {tf}
        </button>
      ))}
    </div>
  );
}