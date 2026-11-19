import Icon from "../Icon/Icon.jsx";
import "./CommentCard.css";

function CommentCard({ comment, disabled, onToggleReaction }) {
  const date = comment.createdAt ? new Intl.DateTimeFormat("ru-RU", { dateStyle: "medium" }).format(new Date(comment.createdAt)) : "";
  return <article className="comment-card"><div className="comment-card__avatar" aria-hidden="true">{comment.initials || comment.authorName?.slice(0, 2)}</div><div className="comment-card__content"><div className="comment-card__meta"><strong>{comment.author?.displayName || comment.authorName}</strong><time>{date}</time></div><p>{comment.text || comment.content}</p><button aria-pressed={Boolean(comment.isReacted)} className={comment.isReacted ? "active" : ""} disabled={disabled} onClick={onToggleReaction} type="button"><Icon name="spark" size={15} /> Полезно <span>{comment.reactionsCount ?? comment.reactions ?? 0}</span></button></div></article>;
}

export default CommentCard;
