import { Link, NavLink } from "react-router-dom";
import Icon from "../ui/Icon.jsx";

function Header() {
  return (
    <header className="site-header">
      <div className="header-inner">
        <Link className="site-brand" to="/" aria-label="MentorProof — главная">
          <span className="site-brand-mark">M</span>
          <span>MentorProof</span>
        </Link>

        <nav className="desktop-nav" aria-label="Основная навигация">
          <NavLink to="/" end>Главная</NavLink>
          <a href="#hubs">Хабы</a>
          <a href="#feed">Обсуждения</a>
          <a href="#about">О платформе</a>
        </nav>

        <div className="header-actions">
          <button className="icon-action" type="button" aria-label="Уведомления">
            <Icon name="bell" size={19} />
            <span className="notification-dot" />
          </button>
          <Link className="login-link" to="/login">Войти</Link>
          <Link className="header-cta" to="/register">Создать аккаунт</Link>
        </div>
      </div>
    </header>
  );
}

export default Header;
