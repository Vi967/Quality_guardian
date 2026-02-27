import React from "react";

const Settings: React.FC = () => {
  const handleThemeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const theme = e.target.value as "light" | "dark";
    console.log("Changing theme to", theme);        // debug
    document.body.setAttribute("data-theme", theme);
    localStorage.setItem("ai_dq_theme", theme);
  };

  const currentTheme =
    (document.body.getAttribute("data-theme") as "light" | "dark") ||
    ((localStorage.getItem("ai_dq_theme") as "light" | "dark" | null) ??
      "light");

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", padding: "0 16px" }}>
      <h1 style={{ marginBottom: 20 }}>Settings</h1>

      <div
        style={{
          background: "var(--card-bg)",
          padding: 20,
          borderRadius: 12,
          boxShadow: "0 2px 8px rgba(0,0,0,0.06)",
        }}
      >
        <label
          style={{
            display: "block",
            marginBottom: 8,
            fontWeight: 600,
            fontSize: 14,
            color: "var(--text-muted)",
          }}
        >
          Theme
        </label>
        <select
          value={currentTheme}
          onChange={handleThemeChange}
          style={{
            padding: "8px 10px",
            borderRadius: 6,
            border: "1px solid #ced4da",
            fontSize: 14,
            backgroundColor: "var(--card-bg)",
            color: "var(--text-color)",
          }}
        >
          <option value="light">Light</option>
          <option value="dark">Dark</option>
        </select>
      </div>
    </div>
  );
};

export default Settings;
