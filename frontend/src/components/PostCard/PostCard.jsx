import Icon from "../ui/Icon.jsx";

function PostCard({ post, onOpen }) {
  return (
    <article className="feed-card">
      <div className="post-author-row">
        <span className={`post-avatar tone-${post.tone}`}>{post.initials}</span>
        <div className="post-author-copy">
          <strong>{post.author}</strong>
          <span>{post.role} · {post.time}</span>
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
        <button type="button" onClick={() => onOpen(post)}>
          Открыть обсуждение <Icon name="arrow" size={17} />
        </button>
      </div>
    </article>
  );
}

export default PostCard;
