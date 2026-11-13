import {
  Route,
  Routes,
  useNavigate,
  useParams,
} from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import AuthPage from "./pages/AuthPage/AuthPage.jsx";
import MainPage from "./pages/MainPage/MainPage.jsx";
import NotFoundPage from "./pages/NotFoundPage/NotFoundPage.jsx";
import ProfilePage from "./pages/ProfilePage/ProfilePage.jsx";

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

function PublicProfileRoute() {
  const navigate = useNavigate();
  const { userId } = useParams();
  return <ProfilePage isOwnProfile={false} userId={userId} navigate={navigate} />;
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<MainPage />} />
      <Route path="/login" element={<AuthRoute mode="login" />} />
      <Route path="/register" element={<AuthRoute mode="register" />} />
      <Route path="/profile" element={<OwnProfileRoute />} />
      <Route path="/users/:userId" element={<PublicProfileRoute />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

export default App;
