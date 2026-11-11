import { StrictMode, useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import AuthApp from "./AuthApp.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import { AuthProvider } from "./context/AuthContext.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";
import "./reset.css";

export function AppRouter() {
  const [pathname, setPathname] = useState(() => window.location.pathname);

  useEffect(() => {
    const handlePopState = () => setPathname(window.location.pathname);
    window.addEventListener("popstate", handlePopState);
    return () => window.removeEventListener("popstate", handlePopState);
  }, []);

  const navigate = useCallback((path) => {
    window.history.pushState({}, "", path);
    setPathname(path);
  }, []);

  if (pathname === "/profile") {
    return (
      <ProtectedRoute navigate={navigate}>
        <ProfilePage isOwnProfile navigate={navigate} />
      </ProtectedRoute>
    );
  }

  if (pathname.startsWith("/users/")) {
    const userId = pathname.slice("/users/".length).split("/")[0] || null;
    return <ProfilePage isOwnProfile={false} userId={userId} navigate={navigate} />;
  }

  const authMode = pathname === "/register" ? "register" : "login";
  return <AuthApp initialMode={authMode} navigate={navigate} />;
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <AuthProvider>
      <AppRouter />
    </AuthProvider>
  </StrictMode>
);

