import { Link } from "react-router-dom";
import Avatar from "../Avatar/Avatar.jsx";
import Logo from "../Logo/Logo.jsx";
import Icon from "../ui/Icon.jsx";
import "./header.css";

function Header({ user = null, onLogout }) {
  return (
    <header className="workspace-header">
      <Link
        className="workspace-header__brand"
        to={user ? "/hubs" : "/about"}
        aria-label="Репка — на главную"
      >
        <Logo size={27} />
        <span>Репка</span>
        <span className="workspace-header__beta">бета</span>
      </Link>

      <div className="workspace-header__actions">
        {user ? (
          <>
            <button className="workspace-header__bell" type="button" aria-label="Уведомления">
              <Icon name="bell" size={17} />
            </button>
            <Link className="workspace-header__user" to="/profile">
              <Avatar src={user.avatarUrl} name={user.displayName} size={28} />
              <span>{user.displayName}</span>
            </Link>
            <button className="workspace-header__logout" type="button" onClick={onLogout}>
              Выйти
            </button>
          </>
        ) : (
          <>
            <Link className="workspace-header__login" to="/login">Войти</Link>
            <Link className="workspace-header__register" to="/register">Зарегистрироваться</Link>
          </>
        )}
      </div>
    </header>
  );
}

export default Header;
