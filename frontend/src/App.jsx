import AuthPage from "./pages/AuthPage/AuthPage.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";

function App() {
  const isOwnProfile = window.location.pathname === "/profile";
  const isPublicProfile = window.location.pathname.startsWith("/users/");

  if (isOwnProfile || isPublicProfile) {
    return <ProfilePage isOwnProfile={isOwnProfile} />;
  }

  return <AuthPage />;
}

export default App;
