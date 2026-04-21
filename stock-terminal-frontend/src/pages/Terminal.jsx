import { useParams } from "react-router-dom";
import { useState, useEffect } from "react";
import ChartPanel from "../components/ChartPanel";
import SignalPanel from "../components/SignalPanel";
import NewsPanel from "../components/NewsPanel";
import "../styles/dashboard.css";
import { getSignal, getIndicators, getNews, getMarketInsight } from "../services/api";

export default function Terminal() {
  const { symbol } = useParams();
  const symbolNS = symbol.endsWith(".NS") ? symbol : symbol + ".NS";
  const [timeframe, setTimeframe] = useState("1d");
  const [signal, setSignal] = useState("Loading...");
  const [signalExplanation, setSignalExplanation] = useState([]);
  const [indicators, setIndicators] = useState([]);
  const [news, setNews] = useState([]);
  const [insight, setInsight] = useState("");
  const [loadingInsight, setLoadingInsight] = useState(false);

  useEffect(() => {
    fetchData();
    // eslint-disable-next-line
  }, [timeframe, symbol]);

  const fetchData = async () => {
    try {
      const signalData = await getSignal(symbolNS, timeframe);
      const indicatorData = await getIndicators(symbolNS, timeframe);
      const newsData = await getNews(symbolNS);
      setSignal(signalData.signal);
      setSignalExplanation(signalData.explanation || []);
      setIndicators(indicatorData);
      setNews(newsData);
      fetchInsight();
    } catch (error) {
      setSignal("Error");
    }
  };
  const fetchInsight = async () => {
    try {
      setLoadingInsight(true);
      const data = await getMarketInsight(symbolNS, timeframe);
      setInsight(data.insight);
    } catch (err) {
      console.error("Insight error:", err);
      setInsight("Failed to load insight");
    } finally {
      setLoadingInsight(false);
    }
  };


 return (
  <div style={{ padding: 20 }}>
    <h2>{symbol} Dashboard</h2>

    {/* Chart */}
    <div className="chart-panel-wrapper" style={{ marginBottom: 10 }}>
      <ChartPanel data={indicators} timeframe={timeframe} />
    </div>

    {/* Timeframe */}
    <div className="timeframe-btns" style={{ margin: "12px 0" }}>
      <button style={{ marginRight: '18px' }} onClick={() => setTimeframe("5m")}>5m</button>
      <button style={{ marginRight: '18px' }} onClick={() => setTimeframe("15m")}>15m</button>
      <button style={{ marginRight: '18px' }} onClick={() => setTimeframe("1h")}>1h</button>
      <button onClick={() => setTimeframe("1d")}>1d</button>
    </div>

    <p>Current timeframe: {timeframe}</p>

    {/* MAIN FLEX LAYOUT */}
    <div style={{ display: "flex", gap: "20px", marginTop: 18 }}>

      {/* LEFT SIDE */}
      <div style={{ flex: 1 }}>
        <SignalPanel signal={signal} explanation={signalExplanation} />

        <div className="insight-panel">
          <h3 style={{ marginTop: 12 }}>Market Insights</h3>
          <p style={{ marginTop: 8 }}>
            {loadingInsight ? "Generating insight..." : insight}
          </p>
        </div>
      </div>

      {/* RIGHT SIDE */}
      <div style={{ flex: 1 }}>
        <NewsPanel news={news} />
      </div>

    </div>
  </div>
);
}
