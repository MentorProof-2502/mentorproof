import { apiRequest } from "./client.js";

// Получение списка диалогов
export async function getConversations() {
  const data = await apiRequest("/conversations");

  return Array.isArray(data)
    ? data
    : data?.items || data?.conversations || [];
}

// Получение сообщений конкретного диалога
export async function getMessages(conversationId) {
  const data = await apiRequest(
    `/conversations/${conversationId}/messages`
  );

  return Array.isArray(data)
    ? data
    : data?.items || data?.messages || [];
}

// Отправка сообщения
export function sendMessage(conversationId, payload) {
  return apiRequest(
    `/conversations/${conversationId}/messages`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    }
  );
}

// Отметка сообщений о прочтении
export function markConversationAsRead(conversationId) {
  return apiRequest(
    `/conversations/${conversationId}/read`,
    {
      method: "POST",
    }
  );
}

// Отправка приглашения в личную переписку
export function sendConversationInvitation(payload) {
  return apiRequest("/conversations/invitations", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
