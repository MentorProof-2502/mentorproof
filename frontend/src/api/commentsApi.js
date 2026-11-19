import { apiRequest } from "./client.js";

export async function getPostComments(postId) {
  const data = await apiRequest(`/posts/${postId}/comments`, { skipAuth: true });
  return Array.isArray(data) ? data : data?.items || [];
}

export function addCommentReaction(commentId) {
  return apiRequest(`/comments/${commentId}/reactions`, { method: "POST" });
}

export function removeCommentReaction(commentId) {
  return apiRequest(`/comments/${commentId}/reactions`, { method: "DELETE" });
}
