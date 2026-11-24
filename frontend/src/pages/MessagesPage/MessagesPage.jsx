import { useEffect, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";

import SiteHeader from "../../components/SiteHeader/SiteHeader.jsx";
import WorkspaceSidebar from "../../components/WorkspaceSidebar/WorkspaceSidebar.jsx";
import Avatar from "../../components/Avatar/Avatar.jsx";

import { useAuth } from "../../context/AuthContext.jsx";

import {
  getConversations,
  getMessages,
  sendMessage,
  markConversationAsRead,
  sendConversationInvitation,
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


function MessagesPage() {
  const { conversationId } = useParams();
  const [searchParams] = useSearchParams();

  const auth = useAuth();
  const user = auth?.user;

  const recipientId = searchParams.get("userId");

  const [conversations, setConversations] = useState([]);
  const [messages, setMessages] = useState([]);
  const [invitations, setInvitations] = useState([]);

  const [messageText, setMessageText] = useState("");

  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const selectedConversation = conversationId
    ? conversations.find((item) => String(item.id) === String(conversationId)) || null
    : null;

  // Загружаем список диалогов
  useEffect(() => {
    let cancelled = false;

    async function loadConversations() {
      try {
        const data = await getConversations();
        if (cancelled) return;

        setConversations(data);
        setInvitations(data.invitations || []);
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

    loadConversations();

    return () => {
      cancelled = true;
    };
  }, []);

  // Загружаем сообщения выбранного диалога
  useEffect(() => {
    if (!conversationId) {
      return;
    }

    let cancelled = false;

    async function loadMessages() {
      try {
        const data = await getMessages(conversationId);

        if (!cancelled) {
          setMessages(data);
        }

        await markConversationAsRead(conversationId);

      } catch (err) {
        if (!cancelled) {
          setError(
            err.message || "Не удалось загрузить сообщения."
          );
        }
      }
    }

    loadMessages();

    return () => {
      cancelled = true;
    };
  }, [conversationId]);


  // Отправляем сообщение
  async function handleSendMessage(event) {
    event.preventDefault();

    const content = messageText.trim();

    if (!content || !conversationId) return;

    setSending(true);
    setError("");

    try {
      const created = await sendMessage(
        conversationId,
        { content }
      );

      setMessages((previous) => [
        ...previous,
        created,
      ]);

      setMessageText("");

    } catch (err) {
      setError(
        err.message || "Не удалось отправить сообщение."
      );
    } finally {
      setSending(false);
    }
  }


  // Отправляем приглашение новому собеседнику
  async function handleInvitation() {
    if (!recipientId) return;

    try {
      await sendConversationInvitation({
        recipientId,
      });

      setNotice("Приглашение отправлено.");

    } catch (err) {
      setError(
        err.message || "Не удалось отправить приглашение."
      );
    }
  }


  // Временная обработка кнопок приглашений.
  // Для подключения нужны точные URL backend.
  function handleInvitationAction() {
    setNotice(
      "Ожидается подключение API принятия и отклонения приглашений."
    );
  }


  const currentUserId = user?.id;

  const headerUser = user
    ? {
        displayName: user.displayName || user.email,
        avatarUrl: user.avatarUrl,
      }
    : null;


  const activeMessages = conversationId ? messages : [];

  const otherParticipant = selectedConversation?.participants
    ?.find(
      (participant) =>
        String(participant.id) !== String(currentUserId)
    );


  if (!auth?.isAuthenticated) {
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

      <SiteHeader user={headerUser} />

      <div className="messages-page__layout">

        <WorkspaceSidebar activeItem="Сообщения" />


        <main className="messages-page__main">

          {/* Список диалогов */}
          <aside className="messages-page__sidebar">

            <div className="messages-page__heading">
              <h1>Сообщения</h1>
              <span>{conversations.length}</span>
            </div>


            <div className="messages-page__tabs">
              <span className="active">
                Диалоги
              </span>
              <span>
                Приглашения
                {invitations.length > 0 &&
                  ` (${invitations.length})`}
              </span>
            </div>


            <div className="messages-page__invitation-list">

              {invitations.map((invitation) => (
                <article
                  className="messages-page__invitation"
                  key={invitation.id}
                >
                  <strong>
                    {invitation.sender?.displayName ||
                      "Новый участник"}
                  </strong>

                  <p>
                    {invitation.message ||
                      "Предлагает начать переписку"}
                  </p>

                  <div>
                    <button
                      type="button"
                      onClick={handleInvitationAction}
                    >
                      Принять
                    </button>

                    <button
                      type="button"
                      onClick={handleInvitationAction}
                    >
                      Отклонить
                    </button>
                  </div>
                </article>
              ))}

            </div>


            <div className="messages-page__conversation-list">

              {conversations.map((conversation) => {
                const participant =
                  conversation.participants?.find(
                    (item) =>
                      String(item.id) !==
                      String(currentUserId)
                  ) || conversation.otherParticipant || {};

                const name =
                  participant.displayName ||
                  conversation.title ||
                  "Собеседник";

                return (
                  <Link
                    key={conversation.id}
                    to={`/messages/${conversation.id}`}
                    className={`messages-page__conversation ${
                      String(conversationId) ===
                      String(conversation.id)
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

                      <p>
                        {conversation.lastMessage?.content ||
                          conversation.lastMessage ||
                          "Начните общение"}
                      </p>
                    </div>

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

          </aside>


          {/* Окно переписки */}
          <section className="messages-page__chat">

            {recipientId && !conversationId ? (

              <div className="messages-page__welcome">

                <div className="messages-page__welcome-icon">
                  ✉
                </div>

                <h2>Начните личное общение</h2>

                <p>
                  Отправьте приглашение пользователю,
                  чтобы начать приватную переписку.
                </p>

                <button
                  type="button"
                  onClick={handleInvitation}
                >
                  Отправить приглашение
                </button>

              </div>

            ) : conversationId ? (

              <>

                <div className="messages-page__chat-header">

                  <Avatar
                    src={otherParticipant?.avatarUrl}
                    name={
                      otherParticipant?.displayName ||
                      "Собеседник"
                    }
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

                  {activeMessages.map((message) => {
                    const ownMessage =
                      String(message.senderId) ===
                      String(currentUserId);

                    return (
                      <div
                        key={message.id}
                        className={`messages-page__message ${
                          ownMessage ? "own" : ""
                        }`}
                      >

                        <div className="messages-page__message-bubble">

                          <p>
                            {message.content ||
                              message.text}
                          </p>

                          <time>
                            {formatDate(message.createdAt ||
                              message.sentAt)}
                          </time>

                        </div>

                      </div>
                    );
                  })}

                  {activeMessages.length === 0 && (
                    <p className="messages-page__empty">
                      Сообщений пока нет. Начните общение!
                    </p>
                  )}

                </div>


                <form
                  className="messages-page__composer"
                  onSubmit={handleSendMessage}
                >

                  <textarea
                    value={messageText}
                    onChange={(event) =>
                      setMessageText(event.target.value)
                    }
                    placeholder="Напишите сообщение или отправьте ссылку на учебный материал..."
                    rows={2}
                  />

                  <button
                    type="submit"
                    disabled={
                      sending ||
                      !messageText.trim()
                    }
                  >
                    {sending ? "Отправка..." : "Отправить"}
                  </button>

                </form>

              </>

            ) : (

              <div className="messages-page__welcome">

                <div className="messages-page__welcome-icon">
                  ✉
                </div>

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
        <div
          className="messages-page__toast"
          role="status"
        >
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
