import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import AuthApp from "./AuthApp.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";
import "./reset.css";

const isProfilePage = window.location.pathname === "/profile";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    {isProfilePage ? <ProfilePage /> : <AuthApp />}
  </StrictMode>
);
