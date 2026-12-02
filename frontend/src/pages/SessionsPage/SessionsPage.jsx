import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { getSkills } from "../../api/postsApi.js";
import { createSession, getSessions, updateSessionStatus } from "../../api/sessionsApi.js";
import { createSessionReview, getSessionReview } from "../../api/reviewsApi.js";
import SiteHeader from "../../components/SiteHeader/SiteHeader.jsx";
import SessionCard from "../../components/SessionCard/SessionCard.jsx";
import WorkspaceSidebar from "../../components/WorkspaceSidebar/WorkspaceSidebar.jsx";
import Icon from "../../components/ui/Icon.jsx";
import ReviewModal from "../../components/ReviewModal/ReviewModal.jsx";
import { getMockSessionReview, saveMockSessionReview } from "../../mocks/reviews.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { filterMockSessions } from "../../mocks/sessions.js";
import "./SessionsPage.css";

const STATUS = {
  proposed: "Предложено",
  agreed: "Согласовано",
  in_progress: "В процессе",
  completed: "Завершено",
  under_review: "Требует проверки",
  cancelled: "Отменено",
  rejected: "Отклонено",
};

const TABS = [["all", "Все"], ["mentor", "Я ментор"], ["learner", "Я ученик"]];
const NEXT_STATUS = {
  accept: "agreed",
  reject: "rejected",
  cancel: "cancelled",
  start: "in_progress",
  complete: "completed",
  dispute: "under_review",
};

function SessionsPage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const requestedMentorId = searchParams.get("mentorId");
  const requestedSkillId = searchParams.get("skillId") || "";
  const [role, setRole] = useState("all");
  const [status, setStatus] = useState("all");
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [modal, setModal] = useState(null);
  const [usesMockSessions, setUsesMockSessions] = useState(false);
  const mockSessionUpdates = useRef({});

  async function handleLogout() {
    try {
      await auth?.logout?.();
    } finally {
      navigate("/about");
    }
  }

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      setSessions(await getSessions({ role, status }));
      setUsesMockSessions(false);
    } catch (requestError) {
      if (requestError.status === 404) {
        setUsesMockSessions(true);
        setSessions(
          filterMockSessions({ role, status }).map((session) => ({
            ...session,
            ...mockSessionUpdates.current[session.id],
          })),
        );
      } else {
        setError(requestError.message || "Не удалось загрузить занятия.");
      }
    } finally {
      setLoading(false);
    }
  }, [role, status]);

  useEffect(() => {
    const timer = window.setTimeout(load, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  useEffect(() => {
    if (!notice) return undefined;
    const timer = window.setTimeout(() => setNotice(""), 3200);
    return () => window.clearTimeout(timer);
  }, [notice]);

  function closeProposal() {
    setSearchParams({}, { replace: true });
  }

  function handleSessionCreated(created) {
    setSessions((items) => [created, ...items]);
    setNotice("Предложение занятия отправлено.");
    closeProposal();
  }

  async function action(session, actionName, payload) {
    const nextStatus = NEXT_STATUS[actionName];

    if (usesMockSessions) {
      const updatedSession = { ...session, status: nextStatus };
      mockSessionUpdates.current[session.id] = updatedSession;
      setSessions((items) => items.map((item) => item.id === session.id ? updatedSession : item));
      setNotice(`Демо: статус занятия обновлён — ${STATUS[nextStatus]}.`);
      setModal(null);
      return;
    }

    try {
      const updated = await updateSessionStatus(session.id, actionName, payload);
      setSessions((items) => items.map((item) => item.id === session.id ? { ...item, ...updated } : item));
      setNotice(`Статус занятия обновлён: ${STATUS[updated.status] || "готово"}.`);
      setModal(null);
    } catch (requestError) {
      setNotice(requestError.message || "Не удалось выполнить действие.");
    }
  }

  async function checkReview(session) {
    if (getMockSessionReview(session.id)) {
      setNotice("Отзыв по этому занятию уже оставлен.");
      return;
    }

    if (usesMockSessions) {
      setModal({ type: "review", session, isMock: true });
      return;
    }

    try {
      await getSessionReview(session.id);
      setNotice("Отзыв по этому занятию уже оставлен.");
    } catch (requestError) {
      if (requestError.status === 404) setModal({ type: "review", session, isMock: false });
      else setNotice(requestError.message);
    }
  }

  async function submitReview(session, payload, isMock) {
    try {
      if (isMock) saveMockSessionReview(session, payload);
      else await createSessionReview(session.id, payload);
      setModal(null);
      setNotice(isMock ? "Демо: отзыв сохранён." : "Отзыв сохранён.");
    } catch (requestError) {
      if (requestError.status === 404) {
        saveMockSessionReview(session, payload);
        setModal(null);
        setNotice("Демо: отзыв сохранён. Сервис отзывов ещё не подключён.");
      } else {
        setNotice(requestError.message || "Не удалось сохранить отзыв.");
      }
    }
  }

  const user = auth?.user
    ? { displayName: auth.user.displayName || auth.user.email, avatarUrl: auth.user.avatarUrl }
    : null;

  return (
    <div className="sessions-page">
      <SiteHeader user={user} onLogout={handleLogout} />
      <div className="sessions-layout">
        <WorkspaceSidebar activeItem="Мои занятия" />
        <main className="sessions-main">
          <div className="sessions-container">
            <section className="sessions-intro">
              <div>
                <p className="section-kicker">МОЯ ПРАКТИКА</p>
                <h1>Учебные занятия</h1>
                <span>Здесь хранятся занятия, о которых вы договорились в личной переписке.</span>
              </div>
            </section>

            <section className="sessions-filters" aria-label="Фильтры занятий">
              <div className="sessions-tabs">
                {TABS.map(([id, label]) => (
                  <button
                    className={role === id ? "active" : ""}
                    key={id}
                    onClick={() => setRole(id)}
                    type="button"
                  >
                    {label}
                  </button>
                ))}
              </div>
              <label>
                Статус
                <select value={status} onChange={(event) => setStatus(event.target.value)}>
                  <option value="all">Все статусы</option>
                  {Object.entries(STATUS).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
                </select>
              </label>
            </section>

            {loading && <div className="sessions-state" role="status">Загружаем занятия…</div>}
            {error && (
              <div className="sessions-state sessions-state--error" role="alert">
                <b>Не удалось загрузить занятия</b>
                <span>{error}</span>
                <button onClick={load} type="button">Повторить</button>
              </div>
            )}
            {!loading && !error && usesMockSessions && (
              <p className="sessions-demo-note">Показаны демо-данные: сервис занятий ещё не подключён.</p>
            )}
            {!loading && !error && sessions.length === 0 && (
              <div className="sessions-state">
                <Icon name="book" size={28} />
                <h2>Занятий пока нет</h2>
                <span>Договоритесь о занятии в личной переписке — после этого оно появится здесь.</span>
                <button onClick={() => navigate("/hubs")} type="button">Перейти в хабы</button>
              </div>
            )}

            <section className="sessions-list" aria-label="Список занятий">
              {sessions.map((session) => (
                <SessionCard
                  actions={(
                    <SessionActions
                      currentUserId={auth?.user?.id}
                      onAction={action}
                      onComplete={() => setModal({ type: "complete", session })}
                      onDispute={() => setModal({ type: "dispute", session })}
                      onReview={() => checkReview(session)}
                      session={session}
                    />
                  )}
                  currentUserId={auth?.user?.id}
                  key={session.id}
                  session={session}
                  statusLabel={STATUS[session.status] || session.status}
                />
              ))}
            </section>
          </div>
        </main>
      </div>
      {notice && <div className="page-toast visible" role="status">{notice}</div>}
      {modal?.type === "review" && <ReviewModal onClose={() => setModal(null)} onSubmit={(payload) => submitReview(modal.session, payload, modal.isMock)} session={modal.session} />}
      {requestedMentorId && (
        <SessionProposalModal
          initialSkillId={requestedSkillId}
          mentorId={requestedMentorId}
          onClose={closeProposal}
          onCreated={handleSessionCreated}
        />
      )}
      {modal && modal.type !== "review" && <SessionModal mode={modal} onAction={action} onClose={() => setModal(null)} />}
    </div>
  );
}

function isLearner(session, currentUserId) {
  if (currentUserId && session.student?.id) {
    return String(session.student.id) === String(currentUserId);
  }
  if (session.currentUserRole || session.viewerRole || session.role) {
    return (session.currentUserRole || session.viewerRole || session.role) === "learner";
  }
  return Boolean(session.mentorName);
}

function isMentor(session, currentUserId) {
  if (currentUserId && session.mentor?.id) {
    return String(session.mentor.id) === String(currentUserId);
  }
  if (session.currentUserRole || session.viewerRole || session.role) {
    return (session.currentUserRole || session.viewerRole || session.role) === "mentor";
  }
  return true;
}

function SessionActions({ session, currentUserId, onAction, onComplete, onDispute, onReview }) {
  if (session.status === "proposed") {
    if (isMentor(session, currentUserId)) {
      return (
        <>
          <button onClick={() => onAction(session, "accept")} type="button">Принять</button>
          <button className="quiet" onClick={() => onAction(session, "reject")} type="button">Отклонить</button>
        </>
      );
    }
    return <button className="quiet" onClick={() => onAction(session, "cancel")} type="button">Отменить</button>;
  }
  if (session.status === "agreed") {
    return <><button onClick={() => onAction(session, "start")} type="button">Начать занятие</button><button className="quiet" onClick={() => onAction(session, "cancel")} type="button">Отменить</button></>;
  }
  if (session.status === "in_progress") {
    return <><button onClick={onComplete} type="button">Завершить занятие</button><button className="quiet" onClick={() => onAction(session, "cancel")} type="button">Отменить</button></>;
  }
  if (session.status === "completed") {
    return <>{isLearner(session, currentUserId) && <button onClick={onReview} type="button">Оставить отзыв</button>}<button className="quiet" onClick={onDispute} type="button">Оспорить завершение</button></>;
  }
  return null;
}

function SessionModal({ mode, onAction, onClose }) {
  const [reason, setReason] = useState("");
  const isDispute = mode.type === "dispute";

  function submit(event) {
    event.preventDefault();
    onAction(mode.session, isDispute ? "dispute" : "complete", isDispute ? { reason } : undefined);
  }

  return (
    <div className="session-modal__overlay" onMouseDown={onClose}>
      <form className="session-modal" onMouseDown={(event) => event.stopPropagation()} onSubmit={submit}>
        <div className="session-modal__header">
          <h2>{isDispute ? "Оспорить завершение" : "Завершить занятие"}</h2>
          <button aria-label="Закрыть" onClick={onClose} type="button">×</button>
        </div>
        {isDispute ? (
          <label>
            Причина
            <textarea required value={reason} onChange={(event) => setReason(event.target.value)} />
          </label>
        ) : <p className="session-modal__text">Подтвердите, что занятие завершено. После этого участник сможет оставить отзыв.</p>}
        <div className="session-modal__footer">
          <button className="quiet" onClick={onClose} type="button">Отмена</button>
          <button type="submit">Подтвердить</button>
        </div>
      </form>
    </div>
  );
}

function SessionProposalModal({ mentorId, initialSkillId, onClose, onCreated }) {
  const [skills, setSkills] = useState([]);
  const [skillId, setSkillId] = useState(initialSkillId);
  const [topic, setTopic] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    let cancelled = false;
    getSkills({ limit: 100 })
      .then((data) => {
        if (!cancelled) setSkills(data?.items || []);
      })
      .catch((requestError) => {
        if (!cancelled) setError(requestError.message || "Не удалось загрузить навыки.");
      });
    return () => {
      cancelled = true;
    };
  }, []);

  async function submit(event) {
    event.preventDefault();
    setIsSaving(true);
    setError("");
    try {
      const created = await createSession({
        mentorId,
        skillId,
        topic: topic.trim(),
        message: message.trim() || undefined,
      });
      onCreated(created);
    } catch (requestError) {
      setError(requestError.message || "Не удалось предложить занятие.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="session-modal__overlay" onMouseDown={onClose}>
      <form className="session-modal" onMouseDown={(event) => event.stopPropagation()} onSubmit={submit}>
        <div className="session-modal__header">
          <h2>Предложить занятие</h2>
          <button aria-label="Закрыть" onClick={onClose} type="button">×</button>
        </div>
        <label>
          Навык
          <select required value={skillId} onChange={(event) => setSkillId(event.target.value)}>
            <option value="">Выберите навык</option>
            {skills.map((skill) => <option key={skill.id} value={skill.id}>{skill.name}</option>)}
          </select>
        </label>
        <label>
          Тема занятия
          <input
            maxLength={255}
            placeholder="Например, разбор архитектуры React-приложения"
            required
            value={topic}
            onChange={(event) => setTopic(event.target.value)}
          />
        </label>
        <label>
          Сообщение
          <textarea
            maxLength={10000}
            placeholder="Расскажите, что хотите разобрать"
            value={message}
            onChange={(event) => setMessage(event.target.value)}
          />
        </label>
        {error && <p className="session-modal__error" role="alert">{error}</p>}
        <div className="session-modal__footer">
          <button className="quiet" onClick={onClose} type="button">Отмена</button>
          <button disabled={isSaving} type="submit">
            {isSaving ? "Отправляем…" : "Предложить"}
          </button>
        </div>
      </form>
    </div>
  );
}

export default SessionsPage;
