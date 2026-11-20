import { useEffect, useState } from "react";
import {
  getCategories,
  getSkills,
  createPost,
} from "../../api/postsApi.js";

import "./CreatePostModal.css";

function CreatePostModal({ onClose, onCreated }) {
  // Данные, которые пользователь вводит в форму
  const [title, setTitle] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [skillId, setSkillId] = useState("");
  const [content, setContent] = useState("");

  // Данные, которые получаем с backend
  const [categories, setCategories] = useState([]);
  const [skills, setSkills] = useState([]);

  // Поисковый запрос для поиска навыка
  const [skillQuery, setSkillQuery] = useState("");

  // Состояния интерфейса
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  // Загрузка категорий при открытии модального окна
  useEffect(() => {
    let cancelled = false;

    async function loadCategories() {
      try {
        const data = await getCategories();

        if (!cancelled) {
          setCategories(
            Array.isArray(data) ? data : data?.items || []
          );
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadCategories();

    return () => {
      cancelled = true;
    };
  }, []);

  // Поиск навыков с небольшой задержкой
  useEffect(() => {
    if (skillId || !skillQuery.trim()) {
      return;
    }

    let cancelled = false;

    const timer = setTimeout(async () => {
      try {
        const data = await getSkills({ query: skillQuery, categoryId });

        if (!cancelled) {
          setSkills(data?.items || []);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
          setSkills([]);
        }
      }
    }, 300);

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [categoryId, skillQuery, skillId]);

  // Выбор навыка из списка
  function handleSkillSelect(skill) {
    setSkillId(skill.id);
    setSkillQuery(skill.name);
    setSkills([]);
    setError("");
  }

  // Отправка формы
  async function handleSubmit(event) {
    event.preventDefault();

    setError("");

    // Проверяем обязательные поля
    if (!title.trim()) {
      setError("Введите заголовок публикации");
      return;
    }

    if (!categoryId) {
      setError("Выберите хаб");
      return;
    }

    if (!skillId) {
      setError("Выберите навык из списка");
      return;
    }

    if (!content.trim()) {
      setError("Введите текст публикации");
      return;
    }

    setSubmitting(true);

    try {
      // Формируем данные для отправки на backend
      const post = await createPost({
        categoryId,
        skillId,
        title: title.trim(),
        content: content.trim(),
      });

      // Передаём созданную публикацию родительскому компоненту
      onCreated?.(post);

      // Закрываем модальное окно
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  // Закрытие окна при нажатии Escape
  useEffect(() => {
    function handleKeyDown(event) {
      if (event.key === "Escape") {
        onClose();
      }
    }

    window.addEventListener("keydown", handleKeyDown);

    return () => {
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [onClose]);

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="create-post-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="create-post-title"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="modal-header">
          <h2 id="create-post-title">Создать публикацию</h2>

          <button
            type="button"
            className="modal-close"
            onClick={onClose}
            aria-label="Закрыть"
          >
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          {/* Заголовок */}
          <label>
            Заголовок
            <input
              type="text"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Введите заголовок"
            />
          </label>

          {/* Выбор хаба */}
          <label>
            Хаб
            <select
              value={categoryId}
              onChange={(event) => {
                setCategoryId(event.target.value);
                setSkillId("");
                setSkillQuery("");
                setSkills([]);
                setError("");
              }}
              disabled={loading}
            >
              <option value="">
                {loading ? "Загрузка хабов..." : "Выберите хаб"}
              </option>

              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>

          {/* Поиск навыка */}
          <label>
            Навык
            <input
              type="text"
              value={skillQuery}
              onChange={(event) => {
                setSkillQuery(event.target.value);
                setSkillId("");
                setSkills([]);
                setError("");
              }}
              placeholder="Начните вводить название навыка"
            />
          </label>

          {/* Результаты поиска навыков */}
          {skills.length > 0 && (
            <div className="skill-suggestions">
              {skills.map((skill) => (
                <button
                  type="button"
                  key={skill.id}
                  onClick={() => handleSkillSelect(skill)}
                >
                  {skill.name}
                </button>
              ))}
            </div>
          )}

          {/* Текст публикации */}
          <label>
            Текст публикации
            <textarea
              value={content}
              onChange={(event) => setContent(event.target.value)}
              placeholder="Опишите свой вопрос или предложение"
              rows={5}
            />
          </label>

          {/* Сообщение об ошибке */}
          {error && (
            <p className="form-error">
              {error}
            </p>
          )}

          {/* Кнопка отправки */}
          <button
            type="submit"
            className="create-post-submit"
            disabled={submitting || loading}
          >
            {submitting ? "Отправка..." : "Опубликовать"}
          </button>
        </form>
      </div>
    </div>
  );
}

export default CreatePostModal;
