import React, { useEffect, useState } from "react";
import axios from "axios";

type AnalyzeResponse = {
  db_name: string;
  report_text: string;
  report_structured: {
    executive_summary?: string;
    inventory_recommendations?: any[];
    pricing_recommendations?: any[];
    marketing_recommendations?: any[];
    [key: string]: any;
  };
};

const API_BASE = "http://localhost:8000";

const App: React.FC = () => {
  const [databases, setDatabases] = useState<string[]>([]);
  const [selectedDb, setSelectedDb] = useState<string>("");
  const [loadingDbs, setLoadingDbs] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);

  useEffect(() => {
    const fetchDbs = async () => {
      try {
        setLoadingDbs(true);
        const res = await axios.get<string[]>(`${API_BASE}/databases`);
        setDatabases(res.data);
        if (res.data.length > 0) {
          setSelectedDb(res.data[0]);
        }
      } catch (e) {
        setError("Failed to load databases.");
      } finally {
        setLoadingDbs(false);
      }
    };

    fetchDbs();
  }, []);

  const handleAnalyze = async () => {
    if (!selectedDb) {
      setError("Please select a database first.");
      return;
    }
    setError(null);
    setAnalyzing(true);
    setResult(null);
    try {
      const res = await axios.post<AnalyzeResponse>(`${API_BASE}/analyze`, {
        db_name: selectedDb
      });
      setResult(res.data);
    } catch (e: any) {
      if (e.response?.data?.detail) {
        setError(`Analyze failed: ${e.response.data.detail}`);
      } else {
        setError("Failed to analyze database.");
      }
    } finally {
      setAnalyzing(false);
    }
  };

  const r = result?.report_structured;

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI Business Decision Copilot</h1>
        <p>Select a SQLite database and run the multi-agent analysis.</p>
      </header>

      <section className="card">
        <h2>1. Choose SQLite database (from ./data)</h2>
        {loadingDbs ? (
          <p>Loading databases...</p>
        ) : databases.length === 0 ? (
          <p>No .db files found in the data folder.</p>
        ) : (
          <select
            value={selectedDb}
            onChange={(e) => setSelectedDb(e.target.value)}
          >
            {databases.map((db) => (
              <option key={db} value={db}>
                {db}
              </option>
            ))}
          </select>
        )}
        <button onClick={handleAnalyze} disabled={analyzing || !selectedDb}>
          {analyzing ? "Analyzing..." : "Analyze"}
        </button>
        {error && <p className="error">{error}</p>}
      </section>

      {result && (
        <section className="card">
          <h2>2. Analysis Results for {result.db_name}</h2>
          <h3>Executive Summary</h3>
          <p>{r?.executive_summary ?? "No summary available."}</p>

          <div className="grid">
            <div>
              <h3>Inventory Recommendations</h3>
              {r?.inventory_recommendations &&
              r.inventory_recommendations.length > 0 ? (
                <pre>{JSON.stringify(r.inventory_recommendations, null, 2)}</pre>
              ) : (
                <p>No inventory recommendations.</p>
              )}
            </div>
            <div>
              <h3>Pricing Recommendations</h3>
              {r?.pricing_recommendations &&
              r.pricing_recommendations.length > 0 ? (
                <pre>{JSON.stringify(r.pricing_recommendations, null, 2)}</pre>
              ) : (
                <p>No pricing recommendations.</p>
              )}
            </div>
            <div>
              <h3>Marketing Recommendations</h3>
              {r?.marketing_recommendations &&
              r.marketing_recommendations.length > 0 ? (
                <pre>{JSON.stringify(r.marketing_recommendations, null, 2)}</pre>
              ) : (
                <p>No marketing recommendations.</p>
              )}
            </div>
          </div>

          <details>
            <summary>Show full raw text report</summary>
            <pre>{result.report_text}</pre>
          </details>

          <details>
            <summary>Show full JSON</summary>
            <pre>{JSON.stringify(r, null, 2)}</pre>
          </details>
        </section>
      )}
    </div>
  );
};

export default App;

