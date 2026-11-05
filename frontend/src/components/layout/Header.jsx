import { Link, NavLink } from "react-router-dom";
import Icon from "../ui/Icon.jsx";

function Header({ user, onLogout }) {
  return (
    <header className="site-header">
      <div className="header-inner">
        <Link className="site-brand" to="/" aria-label="Репка — главная">
          <span className="site-brand-mark">Р</span>
          <span>Репка</span>
        </Link>

        <nav className="desktop-nav" aria-label="Основная навигация">
          <NavLink to="/" end>Главная</NavLink>
          <a href="#hubs">Хабы</a>
        </nav>

        <div className="header-actions">
          {user ? (
            <>
              <button className="icon-action" type="button" aria-label="Уведомления"><Icon name="bell" size={19} /></button>
              <Link className="header-user" to="/profile">
                <span>{user.initials}</span><strong>{user.displayName}</strong>
              </Link>
              <button className="logout-button" type="button" onClick={onLogout}>Выйти</button>
            </>
          ) : (
            <>
              <Link className="login-link" to="/login">Войти</Link>
              <Link className="header-cta" to="/register">Зарегистрироваться</Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}

export default Header;
