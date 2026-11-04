import { Link } from "react-router-dom";
import "./NotFoundPage.css";

function NotFoundPage() {
  return (
    <main className="not-found-page">
      <p>404</p>
      <h1>Такой страницы пока нет</h1>
      <span>Вернитесь в сообщество — там точно найдётся что-то полезное.</span>
      <Link to="/">На главную</Link>
    </main>
  );
}

export default NotFoundPage;
