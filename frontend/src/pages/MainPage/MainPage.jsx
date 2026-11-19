import { useNavigate } from "react-router-dom";
import { useEffect, useMemo, useRef, useState } from "react";
import CategoryTabs from "../../components/CategoryTabs/CategoryTabs.jsx";
import CreatePostModal from "../../components/CreatePostModal/CreatePostModal.jsx";
import FeedSidebar from "../../components/FeedSidebar/FeedSidebar.jsx";
import SiteHeader from "../../components/SiteHeader/SiteHeader.jsx";
import PostCard from "../../components/PostCard/PostCard.jsx";
import Icon from "../../components/Icon/Icon.jsx";
import WorkspaceSidebar from "../../components/WorkspaceSidebar/WorkspaceSidebar.jsx";
import { useAuth } from "../../context/AuthContext.jsx";
import useDebouncedValue from "../../hooks/useDebouncedValue.js";
import { categories, posts, skills } from "../../mocks/posts.js";
import "./MainPage.css";

const PAGE_SIZE = 3;

function MainPage() {
  const navigate = useNavigate();
  const auth = useAuth();
  const [query, setQuery] = useState("");
  const [activeCategory, setActiveCategory] = useState("all");
  const [activeSkill, setActiveSkill] = useState("all");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [isLoading, setIsLoading] = useState(true);
  const [notice, setNotice] = useState("");
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const filterLoadingTimer = useRef(null);
  const currentUser = auth?.user
    ? {
        displayName: auth.user.displayName || auth.user.email,
        avatarUrl: auth.user.avatarUrl,
      }
    : null;
  const debouncedQuery = useDebouncedValue(query);

  useEffect(() => {
    const timer = window.setTimeout(() => setIsLoading(false), 380);
    return () => window.clearTimeout(timer);
  }, []);

  useEffect(() => {
    function focusSearch(event) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        document.querySelector(".dashboard-search input")?.focus();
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

  useEffect(
    () => () => {
      if (filterLoadingTimer.current) {
        window.clearTimeout(filterLoadingTimer.current);
      }
    },
    [],
  );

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

  function simulateFilterLoading(nextAction) {
    if (filterLoadingTimer.current) {
      window.clearTimeout(filterLoadingTimer.current);
    }
    setIsLoading(true);
    nextAction();
    setVisibleCount(PAGE_SIZE);
    filterLoadingTimer.current = window.setTimeout(() => setIsLoading(false), 260);
  }

  function selectCategory(categoryId) {
    simulateFilterLoading(() => setActiveCategory(categoryId));
  }

  function selectSkill(skillId) {
    simulateFilterLoading(() => setActiveSkill(skillId));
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

  async function handleLogout() {
    await auth?.logout?.();
    showIntegrationNotice("Вы вышли из аккаунта.");
  }

  return (
    <div className="main-page">
      <SiteHeader user={currentUser} onLogout={handleLogout} />

      <div className={currentUser ? "main-workspace" : "main-workspace main-workspace--guest"}>
        {currentUser && <WorkspaceSidebar activeItem="Хабы" />}

        <main className={`main-content${currentUser ? " main-content--authenticated" : " main-content--guest"}`}>
          <div className="dashboard-container">
            <section className="dashboard-intro" aria-labelledby="feed-title">
              <div>
                <p className="section-kicker">ОБЩАЯ ЛЕНТА</p>
                <h1 id="feed-title">Здесь знания становятся практикой</h1>
                <p>
                  Задавайте вопросы, находите единомышленников и превращайте опыт в
                  подтверждённые навыки.
                </p>
              </div>
              <button
                className="create-post-button"
                type="button"
                onClick={() => (currentUser ? setIsCreateOpen(true) : navigate("/login"))}
              >
                <span aria-hidden="true">+</span>{" "}
                {currentUser ? "Задать вопрос" : "Войти, чтобы задать вопрос"}
              </button>
            </section>

            <section className="feed-controls" aria-label="Поиск и фильтры ленты">
              <label className="dashboard-search">
                <Icon name="search" size={18} />
                <span className="sr-only">Поиск по темам и навыкам</span>
                <input
                  type="search"
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="Поиск по вопросам, навыкам и авторам"
                />
                <kbd>⌘ K</kbd>
              </label>
              <CategoryTabs
                categories={categories}
                activeId={activeCategory}
                onChange={selectCategory}
              />
            </section>

            <div className="dashboard-grid" id="hubs">
              <section className="feed-section" aria-labelledby="feed-list-title">
                <div className="feed-section__heading">
                  <div>
                    <p className="section-kicker">СВЕЖИЕ ВОПРОСЫ</p>
                    <h2 id="feed-list-title">Обсуждения в хабах</h2>
                  </div>
                  <span>{filteredPosts.length} тем</span>
                </div>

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
                        onContact={(selectedPost) =>
                          showIntegrationNotice(
                            `Сообщение для ${selectedPost.author} будет доступно после подключения личных сообщений.`,
                          )
                        }
                      />
                    ))
                  ) : (
                    <div className="empty-feed">
                      <span><Icon name="search" size={28} /></span>
                      <h3>Публикаций по выбранным фильтрам пока нет</h3>
                      <p>Попробуйте изменить формулировку или посмотреть публикации во всех хабах.</p>
                      <button type="button" onClick={resetFilters}>Сбросить фильтры</button>
                    </div>
                  )}
                  {!isLoading && visibleCount < filteredPosts.length && (
                    <button
                      className="load-more-button"
                      type="button"
                      onClick={() => setVisibleCount((count) => count + PAGE_SIZE)}
                    >
                      Показать ещё
                    </button>
                  )}
                </div>
              </section>

              <FeedSidebar
                user={currentUser}
                skills={skills}
                activeSkill={activeSkill}
                onSkillChange={selectSkill}
                onReset={resetFilters}
                onShowNotice={showIntegrationNotice}
              />
            </div>
          </div>
        </main>
      </div>

      <div className={notice ? "page-toast visible" : "page-toast"} role="status">
        {notice}
      </div>

      {isCreateOpen && (
        <CreatePostModal
          onClose={() => setIsCreateOpen(false)}
          onCreated={() => {
            setIsCreateOpen(false);
            showIntegrationNotice("Публикация создана.");
          }}
        />
      )}
    </div>
  );
}

export default MainPage;
