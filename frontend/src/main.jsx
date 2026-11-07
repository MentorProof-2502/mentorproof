import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource-variable/unbounded";
import AuthApp from "./AuthApp.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";
import "./reset.css";

const isOwnProfile = window.location.pathname === "/profile";
const isPublicProfile = window.location.pathname.startsWith("/users/");

createRoot(document.getElementById("root")).render(
  <StrictMode>
    {isOwnProfile || isPublicProfile ? <ProfilePage isOwnProfile={isOwnProfile} /> : <AuthApp />}
  </StrictMode>
);
