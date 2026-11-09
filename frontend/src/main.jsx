import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import AuthApp from "./AuthApp.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";
import "./reset.css";

const isOwnProfile = window.location.pathname === "/profile";
const isPublicProfile = window.location.pathname.startsWith("/users/");
const authMode = window.location.pathname === "/register" ? "register" : "login";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    {isOwnProfile || isPublicProfile ? (
      <ProfilePage isOwnProfile={isOwnProfile} />
    ) : (
      <AuthApp initialMode={authMode} />
    )}
  </StrictMode>
);
