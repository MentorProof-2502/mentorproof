import { getSkillIcon } from "../../assets/skillIcons.js";
import "./SkillMetricCard.css";

function SkillMetricCard({ skill, tone = 1 }) {
  const iconUrl = skill.iconUrl || getSkillIcon(skill.name);
  const hasStats = skill.completedSessionsCount !== undefined || skill.reviewsCount !== undefined;
  const scoreTone = skill.averageScore <= 2 ? "low" : skill.averageScore <= 4.5 ? "medium" : "high";

  return (
    <article className="skill-metric-card">
      <span className={`skill-metric-card__mark skill-metric-card__mark--tone-${tone}`} aria-hidden="true">
        {iconUrl ? <img src={iconUrl} alt="" /> : skill.name.slice(0, 1)}
      </span>
      <div className="skill-metric-card__main">
        <strong>{skill.name}</strong>
        {skill.averageScore === null ? (
          <span className="no-rating">Пока нет оценок</span>
        ) : (
          <span className={`rating-value skill-metric-card__rating skill-metric-card__rating--${scoreTone}`}><b>{skill.averageScore.toFixed(1)}</b> / 5</span>
        )}
        {hasStats && (
          <small className="skill-metric-card__stats">
            {skill.completedSessionsCount || 0} занятий · {skill.uniqueLearnersCount || 0} учеников · {skill.reviewsCount || 0} отзывов
          </small>
        )}
      </div>
      {skill.isExpertVerified && <span className="verified-skill">Подтверждено экспертом</span>}
    </article>
  );
}

export default SkillMetricCard;
