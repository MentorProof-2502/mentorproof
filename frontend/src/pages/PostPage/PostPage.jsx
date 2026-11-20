import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { addCommentReaction, getPostComments, removeCommentReaction } from "../../api/commentsApi.js";
import { getPost } from "../../api/postsApi.js";
import CommentCard from "../../components/CommentCard/CommentCard.jsx";
import SiteHeader from "../../components/SiteHeader/SiteHeader.jsx";
import WorkspaceSidebar from "../../components/WorkspaceSidebar/WorkspaceSidebar.jsx";
import { useAuth } from "../../context/AuthContext.jsx";
import "./PostPage.css";

function PostPage() {
  const { postId } = useParams();
  const auth = useAuth();
  const [post, setPost] = useState(null);
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [notice, setNotice] = useState("");

  const loadPage = useCallback(async () => {
    setLoading(true);
    setLoadError("");
    try {
      const [postData, commentItems] = await Promise.all([
        getPost(postId),
        getPostComments(postId),
      ]);
      setPost(postData);
      setComments(commentItems);
    } catch (error) {
      setPost(null);
      setComments([]);
      setLoadError(error.status === 404
        ? "Обсуждение не найдено"
        : error.message || "Не удалось загрузить обсуждение.");
    } finally {
      setLoading(false);
    }
  }, [postId]);

  useEffect(() => {
    const timer = window.setTimeout(loadPage, 0);
    return () => window.clearTimeout(timer);
  }, [loadPage]);

  async function toggleReaction(comment) {
    if (!auth?.isAuthenticated) {
      setNotice("Войдите, чтобы отметить полезный комментарий.");
      return;
    }
    if (comment.author?.id === auth.user?.id) {
      setNotice("Нельзя отметить собственный комментарий.");
      return;
    }

    try {
      const updated = comment.isReacted
        ? await removeCommentReaction(comment.id)
        : await addCommentReaction(comment.id);
      setComments((items) => items.map((item) => item.id === comment.id
        ? { ...item, ...updated, isReacted: !comment.isReacted }
        : item));
    } catch (error) {
      setNotice(error.status === 404
        ? "Реакции на комментарии пока не подключены."
        : error.message || "Не удалось обновить реакцию.");
    }
  }

  const user = auth?.user
    ? { displayName: auth.user.displayName || auth.user.email, avatarUrl: auth.user.avatarUrl }
    : null;

  if (loading) {
    return <main className="post-page__missing"><p>Загружаем обсуждение…</p></main>;
  }
  if (loadError || !post) {
    return (
      <main className="post-page__missing">
        <h1>{loadError || "Обсуждение не найдено"}</h1>
        <button onClick={loadPage} type="button">Повторить</button>
        <Link to="/hubs">Вернуться в хабы</Link>
      </main>
    );
  }

  const skillName = post.tags?.[0]?.name || "Без навыка";
  return (
    <div className="post-page">
      <SiteHeader user={user} />
      <div className={`post-page__layout${auth?.isAuthenticated ? "" : " post-page__layout--guest"}`}>
        {auth?.isAuthenticated && <WorkspaceSidebar activeItem="" />}
        <main className="post-page__main">
          <Link className="post-page__back" to="/hubs">← Все хабы</Link>
          <article className="post-page__post">
            <div className="post-page__tags">
              <span>{post.category?.name || "Хаб"}</span>
              <span>{skillName}</span>
            </div>
            <h1>{post.title}</h1>
            <p>{post.content}</p>
            <Link to={`/users/${post.author.id}`}>{post.author.displayName}</Link>
          </article>
          <section className="post-page__comments" aria-labelledby="comments-title">
            <div><p className="section-kicker">ОБСУЖДЕНИЕ</p><h2 id="comments-title">Комментарии</h2></div>
            {comments.length === 0 && <p>Комментариев пока нет.</p>}
            {comments.map((comment) => (
              <CommentCard
                comment={comment}
                disabled={!auth?.isAuthenticated || comment.author?.id === auth?.user?.id}
                key={comment.id}
                onToggleReaction={() => toggleReaction(comment)}
              />
            ))}
          </section>
        </main>
      </div>
      {notice && <div className="page-toast visible" role="status">{notice}</div>}
    </div>
  );
}

export default PostPage;
