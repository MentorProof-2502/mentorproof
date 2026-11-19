import Avatar from "../Avatar/Avatar.jsx";
import Logo from "../Logo/Logo.jsx";
import "./site-header.css";

function BellIcon() {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      width="20"
      height="20"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M18 8a6 6 0 1 0-12 0c0 6-2 7-2 7h16s-2-1-2-7" />
      <path d="M13.7 20a2 2 0 0 1-3.4 0" />
    </svg>
  );
}

function UserActions({ user, onLogout }) {
  const displayName = user.displayName ?? user.name ?? "";
  const unreadCount = Number(user.unreadCount) || 0;

  return (
    <>
      <button
        type="button"
        className="site-header__icon"
        aria-label={unreadCount > 0 ? `Уведомления, ${unreadCount} новых` : "Уведомления"}
      >
        <BellIcon />
        {unreadCount > 0 && (
          <span className="site-header__count" aria-hidden="true">
            {unreadCount > 99 ? "99+" : unreadCount}
          </span>
        )}
      </button>

      <span className="site-header__divider" aria-hidden="true" />

      <a
        className="site-header__user"
        href="/profile"
        aria-label={`Профиль: ${displayName}`}
        title={displayName}
      >
        <Avatar src={user.avatarUrl} name={displayName} size={38} />
        <span className="site-header__user-name">{displayName}</span>
      </a>

      {onLogout && (
        <button className="site-header__logout" type="button" onClick={onLogout}>
          Выйти
        </button>
      )}
    </>
  );
}

export default function SiteHeader({ user = null, beta = true, children, onLogout }) {
  const brandHref = user ? "/hubs" : "/about";

  return (
    <header className="site-header">
      <a className="site-header__brand" href={brandHref} aria-label="Репка — на главную">
        <Logo size={32} />
        <span className="site-header__name">Репка</span>
        {beta && <span className="site-header__beta">бета</span>}
      </a>

      <div className="site-header__actions">
        {children ??
          (user ? (
            <UserActions user={user} onLogout={onLogout} />
          ) : (
            <>
              <a className="site-header__login" href="/login">
                Войти
              </a>
              <a className="site-header__register" href="/register">
                Зарегистрироваться
              </a>
            </>
          ))}
      </div>
    </header>
  );
}
