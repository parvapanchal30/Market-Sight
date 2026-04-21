export const transformChartData = (data) => {
  return {
    candles: data.map(row => ({
      time: row.Date,
      open: row.Open,
      high: row.High,
      low: row.Low,
      close: row.Close,
    })),
    sma: data.map(row => ({
      time: row.Date,
      value: row.sma_20,
    })),
    ema: data.map(row => ({
      time: row.Date,
      value: row.ema_20,
    })),
    bb_upper: data.map(row => ({
      time: row.Date,
      value: row.bb_upper,
    })),
    bb_lower: data.map(row => ({
      time: row.Date,
      value: row.bb_lower,
    })),
  };
};