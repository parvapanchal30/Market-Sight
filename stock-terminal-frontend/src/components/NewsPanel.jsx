import React from "react";

function formatTime(ts) {
  // "2026-03-31 14:55:00" → "31 Mar 14:55"
  const d = new Date(ts.replace(" ", "T"));
  if (isNaN(d)) return ts;
  const day = d.getDate();
  const month = d.toLocaleString("en-US", { month: "short" });
  const hour = d.getHours().toString().padStart(2, "0");
  const min = d.getMinutes().toString().padStart(2, "0");
  return `${day} ${month} ${hour}:${min}`;
}

const sentimentClass = {
  positive: "news-positive",
  negative: "news-negative",
  neutral: "news-neutral",
};

export default function NewsPanel({ news }) {
  return (
    <div className="news-panel">
      <div className="news-header">
        <h2>Latest News</h2>
      </div>
      <div className="news-list">
        {news && news.length > 0 ? (
          news.slice(0, 10).map((item, idx) => (
            <div
              key={idx}
              className={`news-item news-${item.sentiment_label}`}
              onClick={() => window.open(item.url, "_blank")}
              tabIndex={0}
            >
              <div className="headline">{item.headline}</div>
              <div className="meta">
                {item.source} • {formatTime(item.published_time)}
              </div>
            </div>
          ))
        ) : (
          <div className="news-empty">No recent news</div>
        )}
      </div>
    </div>
  );
}