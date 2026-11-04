import { useState } from "react";
import { profile } from "../../mocks/profile.js";
import "./ProfilePage.css";

function ProfilePage() {
  const [showDemoNotice, setShowDemoNotice] = useState(false);

  return (
    <div className="profile-page">
      <header className="profile-header">
        <a className="profile-brand" href="/" aria-label="MentorProof — на главную">
          <span aria-hidden="true">M</span>
          <strong>MentorProof</strong>
        </a>
        <nav aria-label="Основная навигация">
          <a href="/">Главная</a>
          <a href="/#hubs">Хабы</a>
          <a href="/profile" aria-current="page">Профиль</a>
        </nav>
        <div className="profile-header-user" aria-label={`Пользователь ${profile.displayName}`}>
          <span>{profile.initials}</span>
          <strong>{profile.displayName}</strong>
        </div>
      </header>

      <main className="profile-main">
        <div className="profile-breadcrumbs" aria-label="Хлебные крошки">
          <a href="/">Главная</a>
          <span aria-hidden="true">/</span>
          <span>Мой профиль</span>
        </div>

        <section className="profile-hero" aria-labelledby="profile-name">
          <div className="profile-avatar" aria-hidden="true">{profile.initials}</div>
          <div className="profile-identity">
            <p>ЛИЧНЫЙ ПРОФИЛЬ</p>
            <h1 id="profile-name">{profile.displayName}</h1>
            <div className="profile-meta">
              <span>{profile.role}</span>
              <span aria-hidden="true">•</span>
              <span>{profile.location}</span>
            </div>
          </div>
          <button
            className="edit-profile-button"
            type="button"
            onClick={() => setShowDemoNotice(true)}
          >
            <span aria-hidden="true">✎</span>
            Редактировать профиль
          </button>
        </section>

        {showDemoNotice && (
          <div className="profile-notice" role="status">
            Редактирование профиля будет подключено после интеграции с API.
            <button type="button" onClick={() => setShowDemoNotice(false)} aria-label="Закрыть уведомление">×</button>
          </div>
        )}

        <div className="profile-grid">
          <div className="profile-content">
            <section className="profile-card about-card" aria-labelledby="about-title">
              <div className="card-heading">
                <p>О ПОЛЬЗОВАТЕЛЕ</p>
                <h2 id="about-title">О себе</h2>
              </div>
              <p className="profile-bio">{profile.bio}</p>
            </section>

            <section className="profile-card skills-card" aria-labelledby="skills-title">
              <div className="card-heading">
                <p>КОМПЕТЕНЦИИ</p>
                <h2 id="skills-title">Навыки</h2>
              </div>
              <ul className="skill-list">
                {profile.skills.map((skill, index) => (
                  <li key={skill.name}>
                    <span className={`skill-mark tone-${index + 1}`} aria-hidden="true">
                      {skill.name.slice(0, 1)}
                    </span>
                    <div>
                      <strong>{skill.name}</strong>
                      <small>{skill.level}</small>
                    </div>
                    <span className="verified-skill">Подтверждён</span>
                  </li>
                ))}
              </ul>
            </section>
          </div>

          <aside className="profile-sidebar" aria-label="Статистика профиля">
            <section className="profile-card stats-card">
              <p className="sidebar-label">ВКЛАД В СООБЩЕСТВО</p>
              <div className="stat-row">
                <div><strong>{profile.stats.sessions}</strong><span>занятий</span></div>
                <div><strong>{profile.stats.helped}</strong><span>участникам помог</span></div>
                <div><strong>+{profile.stats.karma}</strong><span>кармы</span></div>
              </div>
            </section>

            <section className="profile-card availability-card">
              <span className="availability-dot" aria-hidden="true" />
              <div>
                <strong>Открыта к занятиям</strong>
                <p>Можно предложить совместную практику или обмен опытом.</p>
              </div>
            </section>
          </aside>
        </div>
      </main>

      <footer className="profile-footer">
        <span>© 2026 MentorProof</span>
        <span>Знания становятся ценнее, когда ими делятся.</span>
      </footer>
    </div>
  );
}

export default ProfilePage;
