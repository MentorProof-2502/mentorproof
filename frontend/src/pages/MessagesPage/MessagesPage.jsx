import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import SiteHeader from "../../components/SiteHeader/SiteHeader.jsx";
import WorkspaceSidebar from "../../components/WorkspaceSidebar/WorkspaceSidebar.jsx";
import Avatar from "../../components/Avatar/Avatar.jsx";

import { useAuth } from "../../context/AuthContext.jsx";

import {
  acceptInvitation,
  getConversations,
  getInvitations,
  getMessages,
  markConversationAsRead,
  rejectInvitation,
  sendConversationInvitation,
  sendMessage,
} from "../../api/conversationsApi.js";

import "./MessagesPage.css";


function formatDate(date) {
  if (!date) return "";

  return new Intl.DateTimeFormat("ru-RU", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(date));
}


function getConversationParticipant(conversation, currentUserId) {
  if (!conversation) return {};

  if (conversation.participant) {
    return conversation.participant;
  }

  if (conversation.otherParticipant) {
    return conversation.otherParticipant;
  }

  return (
    conversation.participants?.find(
      (item) => String(item.id) !== String(currentUserId)
    ) || {}
  );
}


function getLastMessagePreview(lastMessage) {
  if (!lastMessage) return "Начните общение";
  if (typeof lastMessage === "string") return lastMessage;
  return lastMessage.text || lastMessage.content || "Начните общение";
}


function MessagesPage() {
  const { conversationId } = useParams();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const auth = useAuth();
  const user = auth?.user;
  const isAuthenticated = Boolean(auth?.isAuthenticated);

  const recipientId = searchParams.get("userId");

  const [conversations, setConversations] = useState([]);
  const [messages, setMessages] = useState([]);
  const [nextCursor, setNextCursor] = useState(null);
  const [invitations, setInvitations] = useState([]);
  const [activeTab, setActiveTab] = useState("conversations");

  const [messageText, setMessageText] = useState("");

  const [loading, setLoading] = useState(true);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [sending, setSending] = useState(false);
  const [inviting, setInviting] = useState(false);
  const [actingInvitationId, setActingInvitationId] = useState(null);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const messagesEndRef = useRef(null);

  async function handleLogout() {
    try {
      await auth?.logout?.();
    } finally {
      navigate("/about");
    }
  }

  const selectedConversation = conversationId
    ? conversations.find((item) => String(item.id) === String(conversationId)) || null
    : null;

  // Загружаем список диалогов и входящих приглашений
  useEffect(() => {
    if (!isAuthenticated) {
      return;
    }

    let cancelled = false;

    async function loadSidebarData() {
      try {
        const [conversationsData, invitationsData] = await Promise.all([
          getConversations(),
          getInvitations("incoming").catch(() => []),
        ]);

        if (cancelled) return;

        setConversations(conversationsData);
        setInvitations(
          invitationsData.filter((item) => item.status === "pending")
        );
      } catch (err) {
        if (!cancelled) {
          setError(err.message || "Не удалось загрузить диалоги.");
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadSidebarData();

    return () => {
      cancelled = true;
    };
  }, [isAuthenticated]);

  // Загружаем сообщения выбранного диалога
  useEffect(() => {
    if (!isAuthenticated || !conversationId) {
      return;
    }

    let cancelled = false;

    async function loadMessages() {
      setLoadingMessages(true);
      setError("");

      try {
        const data = await getMessages(conversationId, { limit: 50 });

        if (cancelled) return;

        // Бэкенд возвращает от новых к старым; в чате показываем сверху вниз к новым
        setMessages(data.items.slice().reverse());
        setNextCursor(data.page?.nextCursor || null);

        await markConversationAsRead(conversationId);

        if (!cancelled) {
          setConversations((previous) =>
            previous.map((item) =>
              String(item.id) === String(conversationId)
                ? { ...item, unreadCount: 0 }
                : item
            )
          );
          messagesEndRef.current?.scrollIntoView({ behavior: "auto" });
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message || "Не удалось загрузить сообщения.");
        }
      } finally {
        if (!cancelled) {
          setLoadingMessages(false);
        }
      }
    }

    loadMessages();

    return () => {
      cancelled = true;
    };
  }, [conversationId, isAuthenticated]);

  // Если перешли по ?userId=... и диалог уже существует, открываем его сразу
  useEffect(() => {
    if (!recipientId || conversationId || conversations.length === 0) {
      return;
    }

    const existing = conversations.find(
      (item) => String(getConversationParticipant(item, user?.id)?.id) === String(recipientId)
    );

    if (existing) {
      navigate(`/messages/${existing.id}`, { replace: true });
    }
  }, [recipientId, conversationId, conversations, user?.id, navigate]);

  // Догружаем более ранние сообщения по курсору
  async function handleLoadOlderMessages() {
    if (!conversationId || !nextCursor || loadingMore) return;

    setLoadingMore(true);
    setError("");

    try {
      const data = await getMessages(conversationId, {
        limit: 50,
        cursor: nextCursor,
      });

      const older = data.items.slice().reverse();
      setMessages((previous) => [...older, ...previous]);
      setNextCursor(data.page?.nextCursor || null);
    } catch (err) {
      setError(err.message || "Не удалось загрузить ранние сообщения.");
    } finally {
      setLoadingMore(false);
    }
  }

  // Отправляем сообщение
  async function handleSendMessage(event) {
    event.preventDefault();

    const text = messageText.trim();

    if (!text || !conversationId || sending) return;

    setSending(true);
    setError("");

    try {
      const created = await sendMessage(conversationId, { text });

      setMessages((previous) => [...previous, created]);
      setConversations((previous) =>
        previous.map((item) =>
          String(item.id) === String(conversationId)
            ? { ...item, lastMessage: created }
            : item
        )
      );
      setMessageText("");

      window.setTimeout(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
      }, 0);
    } catch (err) {
      setError(err.message || "Не удалось отправить сообщение.");
    } finally {
      setSending(false);
    }
  }

  function handleComposerKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSendMessage(event);
    }
  }

  // Отправляем приглашение новому собеседнику
  async function handleInvitation() {
    if (!recipientId || inviting) return;

    setInviting(true);
    setError("");

    try {
      await sendConversationInvitation({ recipientId });
      setNotice("Приглашение отправлено.");
    } catch (err) {
      setError(err.message || "Не удалось отправить приглашение.");
    } finally {
      setInviting(false);
    }
  }

  async function handleAcceptInvitation(invitationId) {
    if (actingInvitationId) return;

    setActingInvitationId(invitationId);
    setError("");

    try {
      const accepted = await acceptInvitation(invitationId);
      setInvitations((previous) =>
        previous.filter((item) => item.id !== invitationId)
      );

      const refreshedConversations = await getConversations();
      setConversations(refreshedConversations);
      setActiveTab("conversations");
      setNotice("Приглашение принято.");

      if (accepted?.conversationId) {
        navigate(`/messages/${accepted.conversationId}`);
      }
    } catch (err) {
      setError(err.message || "Не удалось принять приглашение.");
    } finally {
      setActingInvitationId(null);
    }
  }

  async function handleRejectInvitation(invitationId) {
    if (actingInvitationId) return;

    setActingInvitationId(invitationId);
    setError("");

    try {
      await rejectInvitation(invitationId);
      setInvitations((previous) =>
        previous.filter((item) => item.id !== invitationId)
      );
      setNotice("Приглашение отклонено.");
    } catch (err) {
      setError(err.message || "Не удалось отклонить приглашение.");
    } finally {
      setActingInvitationId(null);
    }
  }

  const currentUserId = user?.id;

  const headerUser = user
    ? {
        displayName: user.displayName || user.email,
        avatarUrl: user.avatarUrl,
      }
    : null;

  const activeMessages = conversationId ? messages : [];
  const otherParticipant = getConversationParticipant(
    selectedConversation,
    currentUserId
  );

  if (!isAuthenticated) {
    return (
      <div className="messages-page">
        <SiteHeader />

        <main className="messages-page__guest">
          <h1>Личные сообщения</h1>

          <p>
            Чтобы пользоваться перепиской,
            необходимо войти в аккаунт.
          </p>

          <Link to="/login">
            Войти
          </Link>
        </main>
      </div>
    );
  }

  return (
    <div className="messages-page">
      <SiteHeader user={headerUser} onLogout={handleLogout} />

      <div className="messages-page__layout">
        <WorkspaceSidebar activeItem="Сообщения" />

        <main className="messages-page__main">
          {/* Список диалогов и приглашений */}
          <aside className="messages-page__sidebar">
            <div className="messages-page__heading">
              <h1>Сообщения</h1>
              <span>{conversations.length}</span>
            </div>

            <div className="messages-page__tabs" role="tablist">
              <button
                type="button"
                role="tab"
                aria-selected={activeTab === "conversations"}
                className={activeTab === "conversations" ? "active" : ""}
                onClick={() => setActiveTab("conversations")}
              >
                Диалоги
              </button>

              <button
                type="button"
                role="tab"
                aria-selected={activeTab === "invitations"}
                className={activeTab === "invitations" ? "active" : ""}
                onClick={() => setActiveTab("invitations")}
              >
                Приглашения
                {invitations.length > 0 && ` (${invitations.length})`}
              </button>
            </div>

            {activeTab === "invitations" ? (
              <div className="messages-page__invitation-list">
                {invitations.map((invitation) => {
                  const isBusy = actingInvitationId === invitation.id;

                  return (
                    <article
                      className="messages-page__invitation"
                      key={invitation.id}
                    >
                      <strong>
                        {invitation.sender?.displayName || "Приглашение в диалог"}
                      </strong>

                      <p>
                        {invitation.message ||
                          `Отправлено ${formatDate(invitation.createdAt)}`}
                      </p>

                      <div>
                        <button
                          type="button"
                          disabled={isBusy}
                          onClick={() => handleAcceptInvitation(invitation.id)}
                        >
                          {isBusy ? "Обработка..." : "Принять"}
                        </button>

                        <button
                          type="button"
                          disabled={isBusy}
                          onClick={() => handleRejectInvitation(invitation.id)}
                        >
                          Отклонить
                        </button>
                      </div>
                    </article>
                  );
                })}

                {!loading && invitations.length === 0 && (
                  <p className="messages-page__empty">
                    Входящих приглашений пока нет.
                  </p>
                )}
              </div>
            ) : (
              <div className="messages-page__conversation-list">
                {conversations.map((conversation) => {
                  const participant = getConversationParticipant(
                    conversation,
                    currentUserId
                  );

                  const name =
                    participant.displayName ||
                    conversation.title ||
                    "Собеседник";

                  return (
                    <Link
                      key={conversation.id}
                      to={`/messages/${conversation.id}`}
                      className={`messages-page__conversation ${
                        String(conversationId) === String(conversation.id)
                          ? "active"
                          : ""
                      }`}
                    >
                      <Avatar
                        src={participant.avatarUrl}
                        name={name}
                        size={42}
                      />

                      <div>
                        <strong>{name}</strong>
                        <p>{getLastMessagePreview(conversation.lastMessage)}</p>
                      </div>

                      {conversation.unreadCount > 0 && (
                        <span
                          className="messages-page__unread"
                          aria-label={`Непрочитанных: ${conversation.unreadCount}`}
                        >
                          {conversation.unreadCount}
                        </span>
                      )}
                    </Link>
                  );
                })}

                {loading && (
                  <p className="messages-page__empty">
                    Загрузка диалогов...
                  </p>
                )}

                {!loading && conversations.length === 0 && (
                  <p className="messages-page__empty">
                    У вас пока нет диалогов.
                  </p>
                )}
              </div>
            )}
          </aside>

          {/* Окно переписки */}
          <section className="messages-page__chat">
            {recipientId && !conversationId ? (
              <div className="messages-page__welcome">
                <div className="messages-page__welcome-icon">✉</div>

                <h2>Начните личное общение</h2>

                <p>
                  Отправьте приглашение пользователю,
                  чтобы начать приватную переписку.
                </p>

                <button
                  type="button"
                  disabled={inviting}
                  onClick={handleInvitation}
                >
                  {inviting ? "Отправка..." : "Отправить приглашение"}
                </button>
              </div>
            ) : conversationId ? (
              <>
                <div className="messages-page__chat-header">
                  <Avatar
                    src={otherParticipant?.avatarUrl}
                    name={otherParticipant?.displayName || "Собеседник"}
                    size={40}
                  />

                  <div>
                    <strong>
                      {otherParticipant?.displayName ||
                        selectedConversation?.title ||
                        "Личный диалог"}
                    </strong>

                    <span>Личная переписка</span>
                  </div>
                </div>

                <div className="messages-page__message-list">
                  {nextCursor && (
                    <button
                      type="button"
                      className="messages-page__load-more"
                      disabled={loadingMore}
                      onClick={handleLoadOlderMessages}
                    >
                      {loadingMore
                        ? "Загрузка..."
                        : "Загрузить ранние сообщения"}
                    </button>
                  )}

                  {loadingMessages && activeMessages.length === 0 ? (
                    <p className="messages-page__empty">
                      Загружаем сообщения...
                    </p>
                  ) : (
                    activeMessages.map((message) => {
                      const ownMessage =
                        String(message.senderId) === String(currentUserId);

                      return (
                        <div
                          key={message.id}
                          className={`messages-page__message ${
                            ownMessage ? "own" : ""
                          }`}
                        >
                          <div className="messages-page__message-bubble">
                            <p>{message.text || message.content}</p>

                            <time>
                              {formatDate(message.createdAt || message.sentAt)}
                            </time>
                          </div>
                        </div>
                      );
                    })
                  )}

                  {!loadingMessages && activeMessages.length === 0 && (
                    <p className="messages-page__empty">
                      Сообщений пока нет. Начните общение!
                    </p>
                  )}

                  <div ref={messagesEndRef} />
                </div>

                <form
                  className="messages-page__composer"
                  onSubmit={handleSendMessage}
                >
                  <textarea
                    value={messageText}
                    onChange={(event) => setMessageText(event.target.value)}
                    onKeyDown={handleComposerKeyDown}
                    placeholder="Напишите сообщение или отправьте ссылку на учебный материал..."
                    rows={2}
                  />

                  <button
                    type="submit"
                    disabled={sending || !messageText.trim()}
                  >
                    {sending ? "Отправка..." : "Отправить"}
                  </button>
                </form>
              </>
            ) : (
              <div className="messages-page__welcome">
                <div className="messages-page__welcome-icon">✉</div>

                <h2>Ваше пространство для общения</h2>

                <p>
                  Выберите диалог слева или начните
                  переписку с автором публикации.
                </p>
              </div>
            )}
          </section>
        </main>
      </div>

      {(error || notice) && (
        <div className="messages-page__toast" role="status">
          <span>{error || notice}</span>

          <button
            type="button"
            onClick={() => {
              setError("");
              setNotice("");
            }}
          >
            ×
          </button>
        </div>
      )}
    </div>
  );
}

export default MessagesPage;
