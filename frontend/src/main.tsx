const savedTheme =
  (localStorage.getItem("ai_dq_theme") as "light" | "dark" | null) || "light";
document.body.setAttribute("data-theme", savedTheme);

import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </React.StrictMode>
);
