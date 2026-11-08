import { useEffect, useState } from "react";
import {
  getAccessToken,
  getMyProfile,
  getPublicProfile,
  logoutUser,
  updateMyProfile,
} from "../../api/client.js";
import { profile as initialProfile } from "../../mocks/profile.js";
import "./ProfilePage.css";

function getInitials(displayName = "") {
  return displayName
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("");
}

function getPublicUserIdFromPath() {
  const match = window.location.pathname.match(/^\/users\/([^/]+)/);
  return match ? match[1] : null;
}

function mergeProfileData(base, apiData) {
  const displayName = apiData.displayName || base.displayName;
  return {
    ...base,
    id: apiData.userId || base.id,
    displayName,
    initials: getInitials(displayName),
    avatarUrl: apiData.avatarUrl ?? "",
    bio: apiData.bio ?? "",
    location: apiData.location ?? "",
    skills: Array.isArray(apiData.skills) ? apiData.skills : [],
    softSkills: apiData.softSkills ?? { averageScore: null, reviewsCount: 0 },
    karma: apiData.karma ?? 0,
    stats: apiData.stats ?? {
      completedSessionsCount: 0,
      reviewsCount: 0,
      uniqueLearnersCount: 0,
    },
    resumeUrl: apiData.resumeUrl ?? "",
  };
}

function Rating({ value }) {
  if (value === null) return <span className="no-rating">Пока нет оценок</span>;
  return <span className="rating-value"><b>{value.toFixed(1)}</b> / 5</span>;
}

function navigateTo(path) {
  window.location.assign(path);
}

function ProfilePage({ isOwnProfile = true, userId = null, navigate = navigateTo }) {
  const [profile, setProfile] = useState(initialProfile);
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [notice, setNotice] = useState("");
  const [formValues, setFormValues] = useState({
    displayName: initialProfile.displayName,
    avatarUrl: initialProfile.avatarUrl,
    bio: initialProfile.bio,
    location: initialProfile.location,
  });

  useEffect(() => {
    let isCancelled = false;
    const targetUserId = userId || (!isOwnProfile ? getPublicUserIdFromPath() : null);

    async function loadProfile() {
      if (isOwnProfile && !getAccessToken()) {
        navigate("/login");
        return;
      }
      if (!isOwnProfile && !targetUserId) {
        return;
      }

      try {
        const data = isOwnProfile
          ? await getMyProfile()
          : await getPublicProfile(targetUserId);

        if (isCancelled || !data) {
          return;
        }

        setProfile((current) => mergeProfileData(current, data));
        setFormValues({
          displayName: data.displayName ?? "",
          avatarUrl: data.avatarUrl ?? "",
          bio: data.bio ?? "",
          location: data.location ?? "",
        });
      } catch (error) {
        if (!isCancelled) {
          setNotice(error?.message || "Не удалось загрузить данные профиля.");
        }
      }
    }

    loadProfile();
    return () => {
      isCancelled = true;
    };
  }, [isOwnProfile, navigate, userId]);

  function updateForm(event) {
    const { name, value } = event.target;
    setFormValues((current) => ({ ...current, [name]: value }));
  }

  async function saveProfile(event) {
    event.preventDefault();
    const displayName = formValues.displayName.trim();
    const bio = formValues.bio.trim();
    if (!displayName || !bio) {
      setNotice("Имя и описание профиля не могут быть пустыми.");
      return;
    }

    const payload = {
      displayName,
      avatarUrl: formValues.avatarUrl?.trim() || null,
      bio,
      location: formValues.location?.trim() || null,
    };

    if (!getAccessToken()) {
      setProfile((current) => ({
        ...current,
        ...formValues,
        displayName,
        bio,
        initials: getInitials(displayName),
      }));
      setIsEditing(false);
      setNotice("Изменения сохранены в демонстрационном режиме.");
      return;
    }

    setIsSaving(true);
    try {
      const updated = await updateMyProfile(payload);
      setProfile((current) => mergeProfileData(current, updated));
      setIsEditing(false);
      setNotice("Изменения профиля сохранены.");
    } catch (error) {
      setNotice(error?.message || "Не удалось сохранить изменения профиля.");
    } finally {
      setIsSaving(false);
    }
  }

  async function handleLogout() {
    try {
      await logoutUser();
    } catch {
      // Локальные токены очищаются в logoutUser независимо от ответа backend.
    } finally {
      navigate("/");
    }
  }

  if (isOwnProfile && !getAccessToken()) {
    return (
      <main className="profile-main" aria-live="polite">
        <p>Для просмотра профиля необходимо войти. Переходим на страницу входа…</p>
      </main>
    );
  }

  return (
    <div className="profile-page">
      <header className="profile-header">
        <a className="profile-brand" href="/" aria-label="Репка — на главную">
          <span aria-hidden="true">Р</span>
          <strong>Репка</strong>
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
              <span>{profile.location || "Город не указан"}</span>
            </div>
          </div>
          {isOwnProfile ? (
            <div className="public-profile-actions">
              <button className="edit-profile-button" type="button" onClick={() => setIsEditing(true)}>
                <span aria-hidden="true">✎</span> Редактировать профиль
              </button>
              <button className="edit-profile-button" type="button" onClick={handleLogout}>
                Выйти
              </button>
            </div>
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
              <button type="submit" disabled={isSaving}>Сохранить</button>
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
              <p className="profile-bio">{profile.bio || "Пользователь пока ничего не рассказал о себе."}</p>
            </section>

            <section className="profile-card skills-card" aria-labelledby="skills-title">
              <div className="card-heading">
                <p>HARD SKILLS</p>
                <h2 id="skills-title">Навыки и оценки</h2>
              </div>
              {profile.skills.length > 0 ? (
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
                      {skill.isExpertVerified && (
                        <span className="verified-skill">Подтверждено экспертом</span>
                      )}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="profile-bio">Навыки пока не добавлены.</p>
              )}
            </section>
          </div>

          <aside className="profile-sidebar" aria-label="Репутация профиля">
            <section className="profile-card reputation-card">
              <p className="sidebar-label">SOFT SKILLS</p>
              <Rating value={profile.softSkills.averageScore} />
              <small>На основе {profile.softSkills.reviewsCount} отзывов после занятий</small>
            </section>
            <section className="profile-card reputation-card karma-card">
              <p className="sidebar-label">ГЛОБАЛЬНАЯ КАРМА</p>
              <strong className="karma-value">
                {profile.karma > 0 ? `+${profile.karma}` : profile.karma}
              </strong>
              <small>Баллы за активность в хабах, публикации, комментарии и реакции</small>
            </section>
            <section className="profile-card reputation-card">
              <p className="sidebar-label">ПРАКТИКА</p>
              <strong>Общая статистика</strong>
              <div className="practice-metrics">
                <span><b>{profile.stats.completedSessionsCount}</b> завершённых занятий</span>
                <span><b>{profile.stats.reviewsCount}</b> отзывов</span>
                <span><b>{profile.stats.uniqueLearnersCount}</b> уникальных учеников</span>
              </div>
            </section>
            {!isOwnProfile && profile.resumeUrl && <a className="resume-link" href={profile.resumeUrl}>Посмотреть резюме кандидата →</a>}
          </aside>
        </div>
      </main>

      <footer className="profile-footer">
        <span>© 2026 Репка</span>
        <span>Знания становятся ценнее, когда ими делятся.</span>
      </footer>
    </div>
  );
}

export default ProfilePage;
