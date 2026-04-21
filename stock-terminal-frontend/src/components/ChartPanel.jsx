import { useEffect, useRef } from "react";
import {
  createChart,
  CandlestickSeries,
  LineSeries
} from "lightweight-charts";

function ChartPanel({ data, timeframe }) {
  const chartContainerRef = useRef(null);
  const chartRef = useRef(null);
  const seriesRef = useRef(null);
  const smaRef = useRef(null);
  const emaRef = useRef(null);
  const bbUpperRef = useRef(null);
  const bbLowerRef = useRef(null);

  // Create chart only once
  useEffect(() => {
    if (!chartContainerRef.current) return;

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { color: "#111" },
        textColor: "#DDD",
      },
      grid: {
        vertLines: { color: "#222" },
        horzLines: { color: "#222" },
      },
      timeScale: {
        timeVisible: true,
        secondsVisible: false, // will toggle based on timeframe later
      },
      localization: {
        timeFormatter: time => {
          const date = new Date(time * 1000);
          return date.toLocaleDateString();
        },
      },
    });

    // dynamically adjust to current container size on mount
    const rect = chartContainerRef.current.getBoundingClientRect();
    chart.applyOptions({ width: rect.width, height: rect.height });

    const candleSeries = chart.addSeries(CandlestickSeries);

    const smaSeries = chart.addSeries(LineSeries, {
      color: "#2962FF",
      lineWidth: 2,
    });

    const emaSeries = chart.addSeries(LineSeries, {
      color: "#FF6D00",
      lineWidth: 2,
    });

    const bbUpperSeries = chart.addSeries(LineSeries, {
      color: "#888888",
      lineWidth: 1,
    });

    const bbLowerSeries = chart.addSeries(LineSeries, {
      color: "#888888",
      lineWidth: 1,
    });

    smaRef.current = smaSeries;
    emaRef.current = emaSeries;
    bbUpperRef.current = bbUpperSeries;
    bbLowerRef.current = bbLowerSeries;

    // Auto resize
    const resizeObserver = new ResizeObserver(entries => {
      const { width, height } = entries[0].contentRect;
      chart.applyOptions({ width, height });
    });

    resizeObserver.observe(chartContainerRef.current);

    chartRef.current = chart;
    seriesRef.current = candleSeries;

    return () => {
      resizeObserver.disconnect();
      chart.remove();
    };
  }, []);

  // Update data when timeframe or incoming rows change
  useEffect(() => {
    if (!data || data.length === 0) return;
    if (
      !seriesRef.current ||
      !smaRef.current ||
      !emaRef.current ||
      !bbUpperRef.current ||
      !bbLowerRef.current
    )
      return;

    const candles = [];
    const smaData = [];
    const emaData = [];
    const bbUpperData = [];
    const bbLowerData = [];

    data.forEach((row) => {
      const rawDate = row.Date || row.Datetime;
      if (!rawDate) return;

      const isoString = typeof rawDate === "string" ? rawDate.replace(" ", "T") : rawDate;
      const dateObj = new Date(isoString);
      if (isNaN(dateObj.getTime())) return;
      const t = Math.floor(dateObj.getTime() / 1000);

      candles.push({
        time: t,
        open: row.Open,
        high: row.High,
        low: row.Low,
        close: row.Close,
      });

      if (row.sma_20 != null) {
        smaData.push({ time: t, value: row.sma_20 });
      }
      if (row.ema_20 != null) {
        emaData.push({ time: t, value: row.ema_20 });
      }
      if (row.bb_upper != null) {
        bbUpperData.push({ time: t, value: row.bb_upper });
      }
      if (row.bb_lower != null) {
        bbLowerData.push({ time: t, value: row.bb_lower });
      }
    });

    if (candles.length === 0) return;

    // sort ascending
    candles.sort((a, b) => a.time - b.time);
    smaData.sort((a, b) => a.time - b.time);
    emaData.sort((a, b) => a.time - b.time);
    bbUpperData.sort((a, b) => a.time - b.time);
    bbLowerData.sort((a, b) => a.time - b.time);

    seriesRef.current.setData(candles);
    smaRef.current.setData(smaData);
    emaRef.current.setData(emaData);
    bbUpperRef.current.setData(bbUpperData);
    bbLowerRef.current.setData(bbLowerData);

    const chart = chartRef.current;

    // always fit content first
    chart.timeScale().fitContent();

    // Ensure it scrolls to latest candle
    chart.timeScale().scrollToPosition(0, false);

    // zoom into the most recent portion of data for intraday frames
    if (timeframe && timeframe !== "1d") {
      const lastTime = candles[candles.length - 1].time;

      // calculate number of bars to display (≈ 2 days worth)
      let barsToShow = candles.length;
      if (timeframe.endsWith("m")) {
        const minutes = parseInt(timeframe, 10);
        barsToShow = Math.ceil((2 * 24 * 60) / minutes);
      } else if (timeframe.endsWith("h")) {
        const hours = parseInt(timeframe, 10);
        barsToShow = Math.ceil((2 * 24) / hours);
      }

      const fromIndex = Math.max(0, candles.length - barsToShow);
      const fromTime = candles[fromIndex]?.time;
      if (fromTime !== undefined) {
        chart.timeScale().setVisibleRange({ from: fromTime, to: lastTime });
      }
    }

    // configure time formatting for axis and tooltip
    // update format according to timeframe
    chart.applyOptions({
      timeScale: {
        secondsVisible: timeframe !== "1d",
        tickMarkFormatter: (time) => {
          let date;
          if (typeof time === "object") {
            if (time.timestamp !== undefined) {
              date = new Date(time.timestamp * 1000);
            } else {
              date = new Date(time.year, time.month - 1, time.day);
            }
          } else {
            date = new Date(time * 1000);
          }
          if (timeframe === "1d") {
            return date.toLocaleDateString();
          }
          const tstr = date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
          // only show date on market open tick (09:15 local)
          if (date.getHours() === 9 && date.getMinutes() === 15) {
            return `${date.toLocaleDateString()} ${tstr}`;
          }
          return tstr;
        },
      },
      localization: {
        timeFormatter: (time) => {
          let date;
          if (typeof time === "object") {
            if (time.timestamp !== undefined) {
              date = new Date(time.timestamp * 1000);
            } else {
              date = new Date(time.year, time.month - 1, time.day);
            }
          } else {
            date = new Date(time * 1000);
          }
          if (timeframe === "1d") {
            return date.toLocaleDateString();
          }
          return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
        },
      },
    });

  }, [data, timeframe]);

  
  // container must have a non-zero size otherwise the chart won't render
  // use viewport width so it expands across the page; the observer will
  // keep it updated when the parent resizes.
  // boxSizing ensures padding/borders don't shrink it.
  return (
    <div
      ref={chartContainerRef}
      style={{
        width: "100%",
        height: "400px",
        boxSizing: "border-box",
      }}
    />
  );
}

export default ChartPanel;