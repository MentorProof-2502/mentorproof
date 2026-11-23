import {
  Navigate,
  Route,
  Routes,
  useNavigate,
  useParams,
} from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import AboutPage from "./pages/AboutPage/AboutPage.jsx";
import AuthPage from "./pages/AuthPage/AuthPage.jsx";
import MainPage from "./pages/MainPage/MainPage.jsx";
import NotFoundPage from "./pages/NotFoundPage/NotFoundPage.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";
import PostPage from "./pages/PostPage/PostPage.jsx";
import SessionsPage from "./pages/SessionsPage/SessionsPage.jsx";
import SkillTreePage from "./pages/SkillTreePage/SkillTreePage.jsx";
import { useAuth } from "./context/AuthContext.jsx";

function HomeRoute() {
  const auth = useAuth();

  if (auth?.isLoading) {
    return null;
  }

  return <Navigate replace to={auth?.isAuthenticated ? "/hubs" : "/about"} />;
}

function AuthRoute({ mode }) {
  const navigate = useNavigate();
  return <AuthPage initialMode={mode} navigate={navigate} />;
}

function OwnProfileRoute() {
  const navigate = useNavigate();
  return (
    <ProtectedRoute navigate={navigate}>
      <ProfilePage isOwnProfile navigate={navigate} />
    </ProtectedRoute>
  );
}

function SessionsRoute() {
  const navigate = useNavigate();
  return <ProtectedRoute navigate={navigate}><SessionsPage /></ProtectedRoute>;
}

function SkillsRoute() {
  const navigate = useNavigate();
  return <ProtectedRoute navigate={navigate}><SkillTreePage /></ProtectedRoute>;
}

function PublicProfileRoute() {
  const navigate = useNavigate();
  const { userId } = useParams();
  return <ProfilePage isOwnProfile={false} userId={userId} navigate={navigate} />;
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomeRoute />} />
      <Route path="/about" element={<AboutPage />} />
      <Route path="/hubs" element={<MainPage />} />
      <Route path="/posts/:postId" element={<PostPage />} />
      <Route path="/login" element={<AuthRoute mode="login" />} />
      <Route path="/register" element={<AuthRoute mode="register" />} />
      <Route path="/profile" element={<OwnProfileRoute />} />
      <Route path="/sessions" element={<SessionsRoute />} />
      <Route path="/skills" element={<SkillsRoute />} />
      <Route path="/users/:userId" element={<PublicProfileRoute />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

export default App;
