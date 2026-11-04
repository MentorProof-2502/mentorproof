import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import AuthApp from "./AuthApp.jsx";
import MainPage from "./pages/MainPage/MainPage.jsx";
import NotFoundPage from "./pages/NotFoundPage/NotFoundPage.jsx";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainPage />} />
        <Route path="/login" element={<AuthApp initialMode="login" />} />
        <Route path="/register" element={<AuthApp initialMode="register" />} />
        <Route path="/auth" element={<Navigate to="/login" replace />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
