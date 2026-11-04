import { useEffect, useMemo, useState } from "react";
import CategoryTabs from "../../components/CategoryTabs/CategoryTabs.jsx";
import HeroSearch from "../../components/HeroSearch/HeroSearch.jsx";
import Header from "../../components/layout/Header.jsx";
import PostCard from "../../components/PostCard/PostCard.jsx";
import Icon from "../../components/ui/Icon.jsx";
import useDebouncedValue from "../../hooks/useDebouncedValue.js";
import { categories, popularSkills, posts } from "../../mocks/posts.js";
import "./MainPage.css";

const upcomingSessions = [
  { day: "12", month: "НОЯ", title: "Разбор UX-кейса", mentor: "с Марией Лебедевой", time: "18:30" },
  { day: "14", month: "НОЯ", title: "Практика английского", mentor: "с Алиной Соколовой", time: "12:00" },
];

function MainPage() {
  const [query, setQuery] = useState("");
  const [activeCategory, setActiveCategory] = useState("all");
  const [isLoading, setIsLoading] = useState(true);
  const [notice, setNotice] = useState("");
  const debouncedQuery = useDebouncedValue(query);

  useEffect(() => {
    const timer = window.setTimeout(() => setIsLoading(false), 380);
    return () => window.clearTimeout(timer);
  }, []);

  useEffect(() => {
    function focusSearch(event) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        document.querySelector(".hero-search input")?.focus();
      }
    }

    window.addEventListener("keydown", focusSearch);
    return () => window.removeEventListener("keydown", focusSearch);
  }, []);

  useEffect(() => {
    if (!notice) return undefined;
    const timer = window.setTimeout(() => setNotice(""), 3200);
    return () => window.clearTimeout(timer);
  }, [notice]);

  const filteredPosts = useMemo(() => {
    const normalizedQuery = debouncedQuery.trim().toLowerCase();

    return posts.filter((post) => {
      const matchesCategory = activeCategory === "all" || post.categoryId === activeCategory;
      const searchableText = [post.title, post.excerpt, post.category, post.skill, post.author]
        .join(" ")
        .toLowerCase();
      return matchesCategory && (!normalizedQuery || searchableText.includes(normalizedQuery));
    });
  }, [activeCategory, debouncedQuery]);

  function selectCategory(categoryId) {
    setIsLoading(true);
    setActiveCategory(categoryId);
    window.setTimeout(() => setIsLoading(false), 260);
  }

  function showIntegrationNotice(message) {
    setNotice(message);
  }

  return (
    <div className="main-page">
      <Header />

      <main>
        <div className="page-container">
          <HeroSearch query={query} onQueryChange={setQuery} />

          <section className="feed-section" id="feed" aria-labelledby="feed-title">
            <div className="feed-heading-row">
              <div>
                <p className="section-kicker">ЖИВЫЕ ОБСУЖДЕНИЯ</p>
                <h2 id="feed-title">Учимся вместе прямо сейчас</h2>
              </div>
              <button
                className="create-post-button"
                type="button"
                onClick={() => showIntegrationNotice("Форма создания публикации подключается отдельным PR.")}
              >
                <span>+</span> Задать вопрос
              </button>
            </div>

            <div id="hubs">
              <CategoryTabs
                categories={categories}
                activeId={activeCategory}
                onChange={selectCategory}
              />
            </div>

            <div className="content-grid">
              <div className="feed-list" aria-live="polite" aria-busy={isLoading}>
                {isLoading ? (
                  Array.from({ length: 3 }, (_, index) => (
                    <div className="post-skeleton" key={index} aria-hidden="true">
                      <span className="skeleton-avatar" />
                      <div><span /><span /><span /></div>
                    </div>
                  ))
                ) : filteredPosts.length > 0 ? (
                  filteredPosts.map((post) => (
                    <PostCard
                      key={post.id}
                      post={post}
                      onOpen={(selectedPost) => showIntegrationNotice(
                        `Страница «${selectedPost.title}» появится в задаче FRONTEND-6.`,
                      )}
                    />
                  ))
                ) : (
                  <div className="empty-feed">
                    <span><Icon name="search" size={28} /></span>
                    <h3>По вашему запросу пока ничего нет</h3>
                    <p>Попробуйте изменить формулировку или посмотреть публикации во всех хабах.</p>
                    <button
                      type="button"
                      onClick={() => {
                        setQuery("");
                        selectCategory("all");
                      }}
                    >
                      Сбросить фильтры
                    </button>
                  </div>
                )}
              </div>

              <aside className="feed-sidebar" aria-label="Дополнительная информация">
                <section className="side-card sessions-card">
                  <div className="side-card-title">
                    <div><span className="side-icon violet"><Icon name="book" size={18} /></span><h3>Ближайшие занятия</h3></div>
                    <button type="button">Все</button>
                  </div>
                  {upcomingSessions.map((session) => (
                    <article className="session-row" key={session.title}>
                      <time><b>{session.day}</b><span>{session.month}</span></time>
                      <div><strong>{session.title}</strong><small>{session.mentor}</small></div>
                      <span>{session.time}</span>
                    </article>
                  ))}
                </section>

                <section className="side-card skills-card">
                  <div className="side-card-title">
                    <div><span className="side-icon mint"><Icon name="compass" size={18} /></span><h3>Популярные навыки</h3></div>
                  </div>
                  <div className="skill-cloud">
                    {popularSkills.map((skill) => (
                      <button key={skill} type="button" onClick={() => setQuery(skill)}>{skill}</button>
                    ))}
                  </div>
                </section>

                <section className="community-card">
                  <span className="community-mark"><Icon name="users" size={24} /></span>
                  <p className="section-kicker">СООБЩЕСТВО НЕДЕЛИ</p>
                  <h3>Дизайн и продукт</h3>
                  <p>1 248 участников обсуждают исследования, интерфейсы и продуктовые решения.</p>
                  <button type="button" onClick={() => selectCategory("design")}>
                    Открыть хаб <Icon name="arrow" size={17} />
                  </button>
                </section>
              </aside>
            </div>
          </section>

          <section className="about-strip" id="about">
            <div>
              <p className="section-kicker">КАК ЭТО РАБОТАЕТ</p>
              <h2>Знания становятся ценнее, когда ими делятся</h2>
            </div>
            <ol>
              <li><span>01</span><b>Задайте вопрос</b><small>Опишите задачу и выберите нужный навык.</small></li>
              <li><span>02</span><b>Найдите человека</b><small>Получите ответ или договоритесь о практике.</small></li>
              <li><span>03</span><b>Подтвердите опыт</b><small>Завершённые занятия формируют репутацию.</small></li>
            </ol>
          </section>
        </div>
      </main>

      <footer className="site-footer">
        <div className="page-container">
          <span>© 2026 MentorProof</span>
          <span>Учиться вместе. Расти на практике.</span>
        </div>
      </footer>

      <div className={notice ? "page-toast visible" : "page-toast"} role="status">
        {notice}
      </div>
    </div>
  );
}

export default MainPage;
