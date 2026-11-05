import { Link } from "react-router-dom";
import Icon from "../ui/Icon.jsx";

function PostCard({ post, onContact }) {
  return (
    <article className="feed-card">
      <div className="post-author-row">
        <Link className={`post-avatar tone-${post.tone}`} to={`/users/${post.authorId}`} aria-label={`Профиль ${post.author}`}>{post.initials}</Link>
        <div className="post-author-copy">
          <Link to={`/users/${post.authorId}`}>{post.author}</Link>
          <span>{post.accountRole} · {post.time}</span>
        </div>
        <button className="more-button" type="button" aria-label={`Меню публикации ${post.title}`}>
          <span /> <span /> <span />
        </button>
      </div>

      <div className="post-tags">
        <span>{post.category}</span>
        <span>{post.skill}</span>
      </div>

      <h3>{post.title}</h3>
      <p>{post.excerpt}</p>

      <div className="post-card-footer">
        <span className="comment-count"><Icon name="chat" size={17} /> {post.comments} ответов</span>
        <button type="button" onClick={() => onContact(post)}>Написать автору</button>
        <Link className="open-post-link" to={`/posts/${post.id}`}>
          Открыть обсуждение <Icon name="arrow" size={17} />
        </Link>
      </div>
    </article>
  );
}

export default PostCard;
