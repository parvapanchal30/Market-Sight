import axios from "axios";

const BASE_URL = "http://localhost:8000";

export const getIndicators = async (symbol, timeframe) => {
  const response = await axios.get(`${BASE_URL}/indicators`, {
    params: { symbol, timeframe },
  });
  return response.data;
};

export const getSignal = async (symbol, timeframe) => {
  const response = await axios.get(`${BASE_URL}/signal`, {
    params: { symbol, timeframe },
  });
  return response.data;
};

// export const getIndicators = (symbol, timeframe) =>
//   axios.get(`${BASE_URL}/indicators`, { params: { symbol, timeframe } });

// export const getSignal = (symbol, timeframe) =>
//   axios.get(`${BASE_URL}/signal`, { params: { symbol, timeframe } });


export const getNews = async (symbol) => {
  const response = await axios.get(`${BASE_URL}/news`, {
    params: { symbol },
  });
  return response.data;
};

export const getMarketInsight = async (symbol, timeframe) => {
  const response = await axios.get(`${BASE_URL}/market-insight`, {
    params: { symbol, timeframe },
  });
  return response.data;
};