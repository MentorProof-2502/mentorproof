import { useEffect, useMemo, useState } from "react";
import CategoryTabs from "../../components/CategoryTabs/CategoryTabs.jsx";
import HeroSearch from "../../components/HeroSearch/HeroSearch.jsx";
import Header from "../../components/layout/Header.jsx";
import PostCard from "../../components/PostCard/PostCard.jsx";
import Icon from "../../components/ui/Icon.jsx";
import useDebouncedValue from "../../hooks/useDebouncedValue.js";
import { categories, posts, skills } from "../../mocks/posts.js";
import "./MainPage.css";

const demoUser = { displayName: "Александра Петрова", initials: "АП" };
const PAGE_SIZE = 3;

function MainPage() {
  const [query, setQuery] = useState("");
  const [activeCategory, setActiveCategory] = useState("all");
  const [activeSkill, setActiveSkill] = useState("all");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [isLoading, setIsLoading] = useState(true);
  const [notice, setNotice] = useState("");
  const [currentUser, setCurrentUser] = useState(() => (
    window.localStorage.getItem("repka-demo-auth") === "true" ? demoUser : null
  ));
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
      const matchesSkill = activeSkill === "all" || post.skillId === activeSkill;
      const searchableText = [post.title, post.excerpt, post.category, post.skill, post.author]
        .join(" ")
        .toLowerCase();
      return matchesCategory && matchesSkill && (!normalizedQuery || searchableText.includes(normalizedQuery));
    });
  }, [activeCategory, activeSkill, debouncedQuery]);

  const visiblePosts = filteredPosts.slice(0, visibleCount);

  function selectCategory(categoryId) {
    setIsLoading(true);
    setActiveCategory(categoryId);
    setVisibleCount(PAGE_SIZE);
    window.setTimeout(() => setIsLoading(false), 260);
  }

  function selectSkill(skillId) {
    setIsLoading(true);
    setActiveSkill(skillId);
    setVisibleCount(PAGE_SIZE);
    window.setTimeout(() => setIsLoading(false), 260);
  }

  function resetFilters() {
    setQuery("");
    setActiveCategory("all");
    setActiveSkill("all");
    setVisibleCount(PAGE_SIZE);
  }

  function showIntegrationNotice(message) {
    setNotice(message);
  }

  return (
    <div className="main-page">
      <Header
        user={currentUser}
        onLogout={() => {
          window.localStorage.removeItem("repka-demo-auth");
          setCurrentUser(null);
        }}
      />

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
                onClick={() => showIntegrationNotice(
                  currentUser
                    ? "Форма создания публикации подключается из задачи FRONTEND-5."
                    : "Войдите, чтобы создать публикацию.",
                )}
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
                  visiblePosts.map((post) => (
                    <PostCard
                      key={post.id}
                      post={post}
                      onContact={(selectedPost) => showIntegrationNotice(`Сообщение для ${selectedPost.author} будет доступно после подключения личных сообщений.`)}
                    />
                  ))
                ) : (
                  <div className="empty-feed">
                    <span><Icon name="search" size={28} /></span>
                    <h3>Публикаций по выбранным фильтрам пока нет</h3>
                    <p>Попробуйте изменить формулировку или посмотреть публикации во всех хабах.</p>
                    <button
                      type="button"
                      onClick={resetFilters}
                    >
                      Сбросить фильтры
                    </button>
                  </div>
                )}
                {!isLoading && visibleCount < filteredPosts.length && (
                  <button className="load-more-button" type="button" onClick={() => setVisibleCount((count) => count + PAGE_SIZE)}>
                    Показать ещё
                  </button>
                )}
              </div>

              <aside className="feed-sidebar" aria-label="Дополнительная информация">
                <section className="side-card skills-card">
                  <div className="side-card-title">
                    <div><span className="side-icon mint"><Icon name="compass" size={18} /></span><h3>Фильтр по навыкам</h3></div>
                  </div>
                  <div className="skill-cloud">
                    {skills.map((skill) => (
                      <button
                        key={skill.id}
                        className={activeSkill === skill.id ? "active" : undefined}
                        type="button"
                        onClick={() => selectSkill(skill.id)}
                      >
                        {skill.name}
                      </button>
                    ))}
                  </div>
                </section>

                <section className="feed-info-card">
                  <span><Icon name="spark" size={21} /></span>
                  <p className="section-kicker">УМНАЯ ЛЕНТА</p>
                  <h3>Найдите нужный опыт</h3>
                  <p>Сочетайте хаб, навык и поисковый запрос. Все фильтры работают вместе.</p>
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
          <span>© 2026 repka</span>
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
