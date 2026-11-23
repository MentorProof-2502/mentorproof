import Avatar from "../Avatar/Avatar.jsx";
import Icon from "../ui/Icon.jsx";
import "./CommentCard.css";

function formatDate(dateString) {
  if (!dateString) return "";

  return new Intl.DateTimeFormat("ru-RU", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(dateString));
}

function CommentCard({
  comment,
  currentUserId,
  onReply,
  onDelete,
  onToggleReaction,
  disabled = false,
}) {
  const author = comment.author || {};

  const authorName =
    author.displayName ||
    comment.authorName ||
    "Пользователь";

  const isOwnComment =
    Boolean(currentUserId) &&
    (author.id === currentUserId ||
      comment.authorId === currentUserId);

  const isDeleted = comment.status === "deleted";

  const commentText = comment.content || comment.text;

  return (
    <article
      className={`comment-card ${
        comment.parentId ? "comment-card--reply" : ""
      }`}
    >
      <Avatar
        src={author.avatarUrl}
        name={authorName}
        size={34}
        className="comment-card__avatar"
      />

      <div className="comment-card__content">

        <div className="comment-card__meta">
          <strong>{authorName}</strong>
          <time>{formatDate(comment.createdAt)}</time>
        </div>

        {isDeleted ? (
          <p className="comment-card__deleted">
            Комментарий удалён
          </p>
        ) : (
          <p className="comment-card__text">
            {commentText}
          </p>
        )}

        {!isDeleted && (
          <div className="comment-card__actions">

            <button
              type="button"
              className={`comment-card__action ${
                comment.isReacted ? "active" : ""
              }`}
              onClick={onToggleReaction}
              disabled={disabled}
              aria-label={`Полезно ${comment.reactionsCount ?? comment.reactions ?? 0}`}
              aria-pressed={Boolean(comment.isReacted)}
            >
              <Icon name="spark" size={14} />
              Полезно
              <span>
                {comment.reactionsCount ?? comment.reactions ?? 0}
              </span>
            </button>

            <button
              type="button"
              className="comment-card__action"
              onClick={onReply}
            >
              Ответить
            </button>

            {isOwnComment && (
              <button
                type="button"
                className="comment-card__action comment-card__delete"
                onClick={onDelete}
              >
                Удалить
              </button>
            )}

          </div>
        )}

      </div>
    </article>
  );
}

export default CommentCard;
