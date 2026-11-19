import { apiRequest } from "./client";

// Получить список категорий (хабов)
export function getCategories() {
  return apiRequest("/api/v1/categories");
}

// Получить список навыков по поисковому запросу
export function getSkills(query) {
  const params = new URLSearchParams({
    query,
    limit: "20",
  });

  return apiRequest(`/api/v1/skills?${params}`);
}

// Создать новую публикацию
export function createPost(post) {
  return apiRequest("/api/v1/posts", {
    method: "POST",
    body: JSON.stringify(post),
  });
}
