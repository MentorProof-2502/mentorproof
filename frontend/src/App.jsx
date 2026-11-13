import { useCallback, useEffect, useState } from "react";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import AuthPage from "./pages/AuthPage/AuthPage.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";

function App() {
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
  return <AuthPage initialMode={authMode} navigate={navigate} />;
}

export default App;
