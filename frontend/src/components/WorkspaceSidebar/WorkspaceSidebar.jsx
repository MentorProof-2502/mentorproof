import "./workspace-sidebar.css";

const workspaceItems = [
  { label: "Хабы", href: "/hubs#hubs", icon: "layers" },
  { label: "Сообщения", href: "/messages", icon: "message", badge: "2" },
  { label: "Мои занятия", href: "/sessions", icon: "book" },
  { label: "Каталог навыков", href: "/skills", icon: "nodes" },
  { label: "Моё резюме", href: "/resume", icon: "file" },
];

const hubItems = ["Аналитика данных", "Разработка", "Карьера и рост"];

function SidebarIcon({ name }) {
  const paths = {
    layers: <><path d="m12 3 8 4.5-8 4.5-8-4.5L12 3Z" /><path d="m4 12 8 4.5 8-4.5" /><path d="m4 16.5 8 4.5 8-4.5" /></>,
    message: <path d="M20 11.5a7 7 0 0 1-7 7H8l-4 2v-9a7 7 0 0 1 7-7h2a7 7 0 0 1 7 7Z" />,
    book: <><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H11v16H6.5A2.5 2.5 0 0 0 4 21.5v-16Z" /><path d="M20 5.5A2.5 2.5 0 0 0 17.5 3H13v16h4.5a2.5 2.5 0 0 1 2.5 2.5v-16Z" /></>,
    nodes: <><path d="M12 4v5m0 6v5M5 8l4 2m6 4 4 2M5 16l4-2m6-4 4-2" /><circle cx="12" cy="3" r="1.5" /><circle cx="12" cy="12" r="2" /><circle cx="12" cy="21" r="1.5" /><circle cx="4" cy="7" r="1.5" /><circle cx="20" cy="7" r="1.5" /><circle cx="4" cy="17" r="1.5" /><circle cx="20" cy="17" r="1.5" /></>,
    file: <><path d="M6 3h8l4 4v14H6V3Z" /><path d="M14 3v5h5M9 14h6m-6 3h4" /></>,
    help: <><circle cx="12" cy="12" r="8" /><path d="M9.8 9a2.3 2.3 0 1 1 3.7 1.8c-.9.6-1.5 1.1-1.5 2.2m0 3h.01" /></>,
  };

  return (
    <svg className="workspace-sidebar__icon" aria-hidden="true" viewBox="0 0 24 24">
      {paths[name]}
    </svg>
  );
}

export default function WorkspaceSidebar({ activeItem = "Хабы" }) {
  return (
    <aside className="workspace-sidebar" aria-label="Рабочее пространство">
      <div>
        <p className="workspace-sidebar__label">Рабочее пространство</p>
        <nav className="workspace-sidebar__nav" aria-label="Разделы рабочего пространства">
          {workspaceItems.map((item) => {
            const isActive = item.label === activeItem;

            return (
              <a
                key={item.label}
                className={`workspace-sidebar__link${isActive ? " workspace-sidebar__link--active" : ""}`}
                href={item.href}
                aria-current={isActive ? "page" : undefined}
              >
                <SidebarIcon name={item.icon} />
                <span>{item.label}</span>
                {item.badge && <span className="workspace-sidebar__badge" aria-hidden="true">{item.badge}</span>}
              </a>
            );
          })}
        </nav>

        <p className="workspace-sidebar__label workspace-sidebar__hubs-label">Мои хабы</p>
        <nav className="workspace-sidebar__nav" aria-label="Мои хабы">
          {hubItems.map((hub) => (
            <a className="workspace-sidebar__link" href="/hubs#hubs" key={hub}>
              <span className="workspace-sidebar__hash" aria-hidden="true">#</span>
              <span>{hub}</span>
            </a>
          ))}
        </nav>
      </div>

      <div className="workspace-sidebar__footer">
        <a className="workspace-sidebar__help" href="/help">
          <SidebarIcon name="help" />
          <span>Правила и помощь</span>
        </a>
        <p>Учиться — друг у друга.<br />Расти через практику.</p>
        <span>Репка · 2026</span>
      </div>
    </aside>
  );
}
