import { useMemo, useState } from "react";
import { profile as initialProfile } from "../../mocks/profile.js";
import "./ProfilePage.css";

function getInitials(displayName) {
  return displayName.trim().split(/\s+/).slice(0, 2).map((part) => part[0]?.toUpperCase()).join("");
}

function Rating({ value }) {
  if (value === null) return <span className="no-rating">Пока нет оценок</span>;
  return <span className="rating-value"><b>{value.toFixed(1)}</b> / 5</span>;
}

function ProfilePage({ isOwnProfile = true }) {
  const [profile, setProfile] = useState(initialProfile);
  const [isEditing, setIsEditing] = useState(false);
  const [notice, setNotice] = useState("");
  const [formValues, setFormValues] = useState({
    displayName: initialProfile.displayName,
    avatarUrl: initialProfile.avatarUrl,
    bio: initialProfile.bio,
    location: initialProfile.location,
  });
  const totalSessions = useMemo(
    () => profile.skills.reduce((sum, skill) => sum + skill.completedSessionsCount, 0),
    [profile.skills],
  );

  function updateForm(event) {
    const { name, value } = event.target;
    setFormValues((current) => ({ ...current, [name]: value }));
  }

  function saveProfile(event) {
    event.preventDefault();
    const displayName = formValues.displayName.trim();
    const bio = formValues.bio.trim();
    if (!displayName || !bio) {
      setNotice("Имя и описание профиля не могут быть пустыми.");
      return;
    }
    setProfile((current) => ({ ...current, ...formValues, displayName, bio, initials: getInitials(displayName) }));
    setIsEditing(false);
    setNotice("Изменения сохранены в демонстрационном режиме.");
  }

  return (
    <div className="profile-page">
      <header className="profile-header">
        <a className="profile-brand" href="/" aria-label="repka — на главную">
          <span aria-hidden="true">Р</span>
          <strong>repka</strong>
        </a>
        <nav aria-label="Основная навигация">
          <a href="/">Главная</a>
          <a href="/#hubs">Хабы</a>
          <a href="/profile" aria-current={isOwnProfile ? "page" : undefined}>Профиль</a>
        </nav>
        <a className="profile-header-user" href="/profile" aria-label={`Пользователь ${profile.displayName}`}>
          <span>{profile.initials}</span>
          <strong>{profile.displayName}</strong>
        </a>
      </header>

      <main className="profile-main">
        <div className="profile-breadcrumbs" aria-label="Хлебные крошки">
          <a href="/">Главная</a>
          <span aria-hidden="true">/</span>
          <span>{isOwnProfile ? "Мой профиль" : "Профиль участника"}</span>
        </div>

        <section className="profile-hero" aria-labelledby="profile-name">
          <div className="profile-avatar" aria-hidden="true">
            {profile.avatarUrl ? <img src={profile.avatarUrl} alt="" /> : profile.initials}
          </div>
          <div className="profile-identity">
            <p>{isOwnProfile ? "ЛИЧНЫЙ ПРОФИЛЬ" : "УЧАСТНИК ПЛАТФОРМЫ"}</p>
            <h1 id="profile-name">{profile.displayName}</h1>
            <div className="profile-meta">
              <span>{profile.role}</span>
              <span aria-hidden="true">•</span>
              <span>{profile.location}</span>
            </div>
          </div>
          {isOwnProfile ? (
            <button className="edit-profile-button" type="button" onClick={() => setIsEditing(true)}>
              <span aria-hidden="true">✎</span> Редактировать профиль
            </button>
          ) : (
            <div className="public-profile-actions">
              <button type="button" onClick={() => setNotice("Создание занятия будет подключено отдельной задачей.")}>Предложить занятие</button>
              <button type="button" onClick={() => setNotice("Личные сообщения будут подключены отдельной задачей.")}>Написать</button>
            </div>
          )}
        </section>

        {notice && (
          <div className="profile-notice" role="status">
            {notice}
            <button type="button" onClick={() => setNotice("")} aria-label="Закрыть уведомление">×</button>
          </div>
        )}

        {isOwnProfile && isEditing && (
          <form className="profile-card edit-profile-form" onSubmit={saveProfile}>
            <div className="card-heading"><p>РЕДАКТИРОВАНИЕ</p><h2>Личные данные</h2></div>
            <div className="edit-fields">
              <label>Имя<input name="displayName" value={formValues.displayName} onChange={updateForm} maxLength={50} /></label>
              <label>Город<input name="location" value={formValues.location} onChange={updateForm} maxLength={100} /></label>
              <label className="wide-field">Ссылка на аватар<input name="avatarUrl" type="url" value={formValues.avatarUrl} onChange={updateForm} placeholder="https://example.com/avatar.jpg" /></label>
              <label className="wide-field">О себе<textarea name="bio" value={formValues.bio} onChange={updateForm} maxLength={500} rows={4} /></label>
            </div>
            <div className="edit-form-actions">
              <button type="button" onClick={() => setIsEditing(false)}>Отмена</button>
              <button type="submit">Сохранить</button>
            </div>
          </form>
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
                <p>HARD SKILLS</p>
                <h2 id="skills-title">Навыки и оценки</h2>
              </div>
              <ul className="skill-list">
                {profile.skills.map((skill, index) => (
                  <li key={skill.name}>
                    <span className={`skill-mark tone-${index + 1}`} aria-hidden="true">
                      {skill.name.slice(0, 1)}
                    </span>
                    <div className="skill-main">
                      <strong>{skill.name}</strong>
                      <Rating value={skill.averageScore} />
                    </div>
                    <div className="skill-metrics">
                      <span><b>{skill.completedSessionsCount}</b> занятий</span>
                      <span><b>{skill.reviewsCount}</b> отзывов</span>
                      <span><b>{skill.uniqueLearnersCount}</b> учеников</span>
                    </div>
                    <span className={skill.isExpertVerified ? "verified-skill" : "unverified-skill"}>
                      {skill.isExpertVerified ? "Подтверждено экспертом" : "Не подтверждено"}
                    </span>
                  </li>
                ))}
              </ul>
            </section>
          </div>

          <aside className="profile-sidebar" aria-label="Репутация профиля">
            <section className="profile-card reputation-card">
              <p className="sidebar-label">SOFT SKILLS</p>
              <strong>Коммуникация</strong>
              <Rating value={profile.softSkills.averageScore} />
              <small>На основе {profile.softSkills.reviewsCount} отзывов после занятий</small>
            </section>
            <section className="profile-card reputation-card karma-card">
              <p className="sidebar-label">ГЛОБАЛЬНАЯ КАРМА</p>
              <strong className="karma-value">+{profile.karma}</strong>
              <small>Баллы за активность в хабах, публикации, комментарии и реакции</small>
            </section>
            <section className="profile-card reputation-card">
              <p className="sidebar-label">ПРАКТИКА</p>
              <strong>{totalSessions} завершённых занятий</strong>
              <small>Суммарно по навыкам пользователя</small>
            </section>
            {!isOwnProfile && profile.resumeUrl && <a className="resume-link" href={profile.resumeUrl}>Посмотреть резюме кандидата →</a>}
          </aside>
        </div>
      </main>

      <footer className="profile-footer">
        <span>© 2026 repka</span>
        <span>Знания становятся ценнее, когда ими делятся.</span>
      </footer>
    </div>
  );
}

export default ProfilePage;
