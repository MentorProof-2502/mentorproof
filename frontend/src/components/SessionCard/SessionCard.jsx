import "./SessionCard.css";

function SessionCard({ actions, session, statusLabel }) {
  const date = session.startsAt || session.startTime || session.createdAt;
  const formattedDate = date
    ? new Intl.DateTimeFormat("ru-RU", { dateStyle: "medium", timeStyle: "short" }).format(new Date(date))
    : "Время уточняется";
  const skillName = session.skill?.name || session.skillName || "Навык не указан";
  const participant = session.otherParticipant?.displayName || session.mentorName || session.learnerName || "Участник";

  return (
    <article className="lesson-card">
      <div className="lesson-card__top">
        <span className={`lesson-card__status lesson-card__status--${session.status}`}>{statusLabel}</span>
        <time dateTime={date}>{formattedDate}</time>
      </div>
      <h2>{session.topic}</h2>
      <p>{skillName} · {participant}</p>
      {actions && <div className="lesson-card__actions">{actions}</div>}
    </article>
  );
}

export default SessionCard;
