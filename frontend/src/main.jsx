import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import AuthApp from "./AuthApp.jsx";
import "./reset.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <AuthApp />
  </StrictMode>
);
