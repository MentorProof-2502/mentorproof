import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import {
  addCommentReaction,
  getPostComments,
  removeCommentReaction,
} from "../../api/commentsApi.js";

import CommentCard from "../../components/CommentCard/CommentCard.jsx";
import SiteHeader from "../../components/SiteHeader/SiteHeader.jsx";
import WorkspaceSidebar from "../../components/WorkspaceSidebar/WorkspaceSidebar.jsx";

import { useAuth } from "../../context/AuthContext.jsx";
import {
  getMockComments,
  toggleMockReaction,
} from "../../mocks/comments.js";
import { posts } from "../../mocks/posts.js";

import "./PostPage.css";

function PostPage() {
  const { postId } = useParams();
  const navigate = useNavigate();
  const auth = useAuth();

  const [comments, setComments] = useState([]);
  const [isMock, setIsMock] = useState(false);
  const [loading, setLoading] = useState(true);
  const [notice, setNotice] = useState("");

  const mockRef = useRef(false);

  const post = posts.find((item) => item.id === postId);

  const loadComments = useCallback(async () => {
    setLoading(true);

    try {
      setComments(await getPostComments(postId));
      mockRef.current = false;
      setIsMock(false);
    } catch (error) {
      if (error.status === 404) {
        setComments(getMockComments(postId));
        mockRef.current = true;
        setIsMock(true);
      } else {
        setNotice(error.message || "Не удалось загрузить комментарии.");
      }
    } finally {
      setLoading(false);
    }
  }, [postId]);

  useEffect(() => {
    const timer = window.setTimeout(loadComments, 0);

    return () => window.clearTimeout(timer);
  }, [loadComments]);

  async function toggleReaction(comment) {
    if (!auth?.isAuthenticated) {
      setNotice("Войдите, чтобы отметить полезный комментарий.");
      return;
    }

    if (comment.authorId === auth.user?.id) {
      setNotice("Нельзя отметить собственный комментарий.");
      return;
    }

    if (mockRef.current) {
      const updated = toggleMockReaction(postId, comment.id);

      setComments((items) =>
        items.map((item) =>
          item.id === comment.id ? updated : item,
        ),
      );

      return;
    }

    try {
      const updated = comment.isReacted
        ? await removeCommentReaction(comment.id)
        : await addCommentReaction(comment.id);

      setComments((items) =>
        items.map((item) =>
          item.id === comment.id
            ? {
                ...item,
                ...updated,
                isReacted: !comment.isReacted,
              }
            : item,
        ),
      );
    } catch (error) {
      if (error.status === 404) {
        mockRef.current = true;
        setIsMock(true);

        const updated = toggleMockReaction(postId, comment.id);

        setComments((items) =>
          items.map((item) =>
            item.id === comment.id ? updated : item,
          ),
        );
      } else {
        setNotice(error.message || "Не удалось обновить реакцию.");
      }
    }
  }

  const user = auth?.user
    ? {
        displayName:
          auth.user.displayName || auth.user.email,
      }
    : null;

  if (!post) {
    return (
      <main className="post-page__missing">
        <h1>Обсуждение не найдено</h1>
        <Link to="/hubs">Вернуться в хабы</Link>
      </main>
    );
  }

  return (
    <div className="post-page">
      <SiteHeader user={user} />

      <div className="post-page__layout">
        {auth?.isAuthenticated && (
          <WorkspaceSidebar activeItem="" />
        )}

        <main className="post-page__main">
          <Link className="post-page__back" to="/hubs">
            ← Все хабы
          </Link>

          <article className="post-page__post">
            <div className="post-page__tags">
              <span>{post.category}</span>
              <span>{post.skill}</span>
            </div>

            <h1>{post.title}</h1>
            <p>{post.excerpt}</p>

            <div className="post-page__author-actions">
              <Link to={`/users/${post.authorId}`}>
                {post.author}
              </Link>

              {auth?.isAuthenticated &&
                String(auth.user?.id) !== String(post.authorId) && (
                  <button
                    type="button"
                    onClick={() =>
                      navigate(`/messages?userId=${post.authorId}`)
                    }
                  >
                    Написать автору
                  </button>
                )}
            </div>
          </article>

          <section
            className="post-page__comments"
            aria-labelledby="comments-title"
          >
            <div>
              <p className="section-kicker">ОБСУЖДЕНИЕ</p>
              <h2 id="comments-title">Комментарии</h2>
            </div>

            {isMock && (
              <p className="post-page__demo">
                Показаны демо-комментарии: сервис обсуждений ещё не подключён.
              </p>
            )}

            {loading && <p>Загружаем комментарии…</p>}

            {!loading && comments.length === 0 && (
              <p>Комментариев пока нет.</p>
            )}

            {comments.map((comment) => (
              <CommentCard
                comment={comment}
                disabled={
                  !auth?.isAuthenticated ||
                  comment.authorId === auth?.user?.id
                }
                key={comment.id}
                onToggleReaction={() => toggleReaction(comment)}
              />
            ))}
          </section>
        </main>
      </div>

      {notice && (
        <div className="page-toast visible" role="status">
          {notice}
        </div>
      )}
    </div>
  );
}

export default PostPage;