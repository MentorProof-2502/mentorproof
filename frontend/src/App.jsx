import { useState } from "react";
import "./App.css";

function App() {
  const [isRegister, setIsRegister] = useState(false);

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState("");

  // Переключение между входом и регистрацией.
  function switchPage() {
    setIsRegister(!isRegister);
    setName("");
    setEmail("");
    setPassword("");
    setErrors({});
    setMessage("");
  }

  // Проверка введённых данных.
  function handleSubmit(event) {
    event.preventDefault();

    const newErrors = {};

    if (isRegister && name.trim() === "") {
      newErrors.name = "Введите имя или псевдоним";
    }

    if (email.trim() === "") {
      newErrors.email = "Введите email";
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      newErrors.email = "Введите корректный email";
    }

    if (password === "") {
      newErrors.password = "Введите пароль";
    }

    setErrors(newErrors);
    setMessage("");

    if (Object.keys(newErrors).length > 0) {
      return;
    }

    setMessage(
      "Поля заполнены правильно. Отправка данных пока не подключена."
    );
  }

  return (
    <main className="page">
      <section className="auth-card">
        <div className="logo">Платформа для обучения</div>

        <h1>{isRegister ? "Создать аккаунт" : "С возвращением!"}</h1>

        <p className="subtitle">
          {isRegister
            ? "Зарегистрируйтесь, чтобы начать"
            : "Войдите в свой аккаунт"}
        </p>

        <form onSubmit={handleSubmit} noValidate>
          {isRegister && (
            <div className="field">
              <label htmlFor="name">Имя или псевдоним</label>
              <input
                id="name"
                type="text"
                placeholder="Как к вам обращаться?"
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
              {errors.name && <p className="error">{errors.name}</p>}
            </div>
          )}

          <div className="field">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              placeholder="example@mail.com"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
            {errors.email && <p className="error">{errors.email}</p>}
          </div>

          <div className="field">
            <label htmlFor="password">Пароль</label>
            <input
              id="password"
              type="password"
              placeholder="Введите пароль"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
            {errors.password && (
              <p className="error">{errors.password}</p>
            )}
          </div>

          <button type="submit">
            {isRegister ? "Зарегистрироваться" : "Войти"}
          </button>

          {message && <p className="success">{message}</p>}
        </form>

        <p className="switch-text">
          {isRegister ? "Уже есть аккаунт?" : "Ещё нет аккаунта?"}{" "}
          <button
            className="link-button"
            type="button"
            onClick={switchPage}
          >
            {isRegister ? "Войти" : "Зарегистрироваться"}
          </button>
        </p>
      </section>
    </main>
  );
}

export default App;