import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "../styles/dashboard.css";
import { logoMap } from "../data/logoMap";

const logoDevToken = import.meta.env.VITE_LOGO_DEV_TOKEN;

const normalizeSymbol = (symbol) => {
  return symbol
    ?.replace(".NS", "")
    ?.replace(".BO", "")
    ?.toUpperCase();
};

export default function Dashboard() {
  const [stocks, setStocks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    let timer;

    const fetchData = async () => {
      setLoading(true);
      try {
        const res = await fetch("http://localhost:8000/nifty50");
        const data = await res.json();
        setStocks(data);
      } catch {
        setStocks([]);
      }
      setLoading(false);
    };

    fetchData();
    timer = setInterval(fetchData, 30000);

    return () => clearInterval(timer);
  }, []);

  const filtered = stocks.filter((s) =>
    s.symbol.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="dashboard">
      <h1>NIFTY 50 </h1>

      <input
        type="text"
        placeholder="Search symbol..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        style={{
          marginBottom: 20,
          padding: 8,
          fontSize: 16,
          width: 220,
        }}
      />

      {loading ? (
        <div className="spinner">Loading...</div>
      ) : (
        <div className="stock-grid">
          {filtered.map((stock) => {
            const cleanSymbol = normalizeSymbol(stock.symbol);
            const domain = logoMap[cleanSymbol]?.trim();

            return (
              <div
                key={stock.symbol}
                className="stock-card"
                onClick={() => navigate(`/stock/${stock.symbol}`)}
                style={{
                  border: "1px solid #222",
                  borderRadius: 10,
                  padding: 18,
                  margin: 4,
                  background: "#181818",
                  cursor: "pointer",
                  boxShadow: "0 2px 8px #0002",
                }}
              >
                <div className="stock-card-content">
                  <img
                    src={
                      domain && logoDevToken
                        ? `https://img.logo.dev/${domain}?token=${logoDevToken}&format=png&retina=true`
                        : "/default-logo.png"
                    }
                    alt={stock.symbol}
                    className="stock-card-logo"
                    onError={(e) => (e.target.src = "/default-logo.png")}
                  />
                  <div style={{ display: "flex", flexDirection: "column", justifyContent: "center" }}>
                    <h3 className="font-semibold" style={{ margin: 0, fontSize: 20 }}>
                      {stock.symbol}
                    </h3>
                    <p style={{ margin: 0, fontSize: 16 }}>₹{stock.price}</p>
                    <span style={{
                      color: stock.change >= 0 ? "#1ecb7a" : "#e74c3c",
                      fontWeight: 500,
                      fontSize: 15,
                      marginTop: 2
                    }}>
                      {stock.change >= 0 ? "+" : ""}{stock.change}%
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
