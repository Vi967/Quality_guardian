import React, { useEffect, useState } from "react";

interface HistoryItem {
  dataset_id: string;
  filename: string;
  records: number;
  columns: string[];
  uploaded_at: string;
}

const History: React.FC = () => {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setLoading(true);
        setError(null);

        // if you use /api prefix only, change to /api/history
        const res = await fetch("http://localhost:8000/history");
        if (!res.ok) {
          throw new Error(`Failed to fetch history: ${res.status} ${res.statusText}`);
        }
        const data = await res.json();
        setItems(data.items || []);
      } catch (err: any) {
        setError(err.message || "Failed to load history");
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  if (loading) {
    return (
      <div style={{ maxWidth: 900, margin: "40px auto", textAlign: "center" }}>
        <p>Loading history...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ maxWidth: 900, margin: "40px auto", textAlign: "center", color: "#dc3545" }}>
        <h2>Could not load history</h2>
        <p>{error}</p>
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <div style={{ maxWidth: 900, margin: "40px auto", textAlign: "center" }}>
        <h2>No datasets yet</h2>
        <p>Upload a dataset from the Upload tab to see it here.</p>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 1000, margin: "40px auto", padding: "0 16px" }}>
      <h1 style={{ marginBottom: 20 }}>Upload History</h1>
      <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff" }}>
        <thead>
          <tr style={{ background: "#f8f9fa" }}>
            <th style={th}>Dataset ID</th>
            <th style={th}>Filename</th>
            <th style={th}>Records</th>
            <th style={th}>Columns</th>
            <th style={th}>Uploaded At</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.dataset_id} style={{ borderBottom: "1px solid #e9ecef" }}>
              <td style={td}>{item.dataset_id}</td>
              <td style={td}>{item.filename}</td>
              <td style={td}>{item.records}</td>
              <td style={td}>{item.columns.length}</td>
              <td style={td}>
                {item.uploaded_at
                  ? new Date(item.uploaded_at).toLocaleString()
                  : "-"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const th: React.CSSProperties = {
  textAlign: "left",
  padding: "10px",
  fontWeight: 600,
  fontSize: 14,
};

const td: React.CSSProperties = {
  padding: "10px",
  fontSize: 14,
};

export default History;
