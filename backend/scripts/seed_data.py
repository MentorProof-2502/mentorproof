"""Скрипт начального наполнения базы данных (Seed Data).

Заполняет справочники категорий (хабов) и профессиональных навыков.
Запуск:
    cd backend && python scripts/seed_data.py
    или
    python backend/scripts/seed_data.py
"""

import asyncio
import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# Добавляем корневую директорию backend в sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.core.database import AsyncSessionLocal  # noqa: E402
from app.models.category import Category  # noqa: E402
from app.models.skill_tag import SkillTag  # noqa: E402

SEED_DATA: dict[str, dict] = {
    "Программирование": {
        "description": "Разработка программного обеспечения, алгоритмы, веб-технологии и базы данных.",
        "skills": [
            ("Python", "Разработка на Python, скрипты, бэкенд и автоматизация"),
            ("JavaScript", "Разработка веб-приложений на JavaScript/TypeScript"),
            ("SQL", "Реляционные базы данных, написание сложных запросов и проектирование схем"),
            ("C++", "Системное и высокопроизводительное программирование"),
            (
                "Алгоритмы и структуры данных",
                "Теория алгоритмов, оценка сложности и решение олимпиадных задач",
            ),
            ("Веб-разработка", "Создание веб-приложений, API и архитектура клиент-сервер"),
            ("Go", "Микросервисная разработка на Golang"),
            ("Docker", "Контейнеризация и оркестрация приложений"),
            ("Git", "Контроль версий, ветвление и командная работа"),
        ],
    },
    "Математика": {
        "description": "Фундаментальная и прикладная математика для анализа данных и алгоритмов.",
        "skills": [
            ("Линейная алгебра", "Векторные пространства, матрицы, преобразования и разложения"),
            ("Дискретная математика", "Теория графов, комбинаторика, математическая логика"),
            ("Математический анализ", "Дифференциальное и интегральное исчисление"),
            ("Теория вероятностей", "Случайные величины, распределения, матстатистика"),
            ("Дифференциальные уравнения", "ОДУ, численные методы и моделирование"),
        ],
    },
    "Иностранные языки": {
        "description": "Изучение иностранных языков, грамматика, разговорная практика и технический перевод.",
        "skills": [
            (
                "Английский (разговорный)",
                "Свободное общение, преодоление языкового барьера, произношение",
            ),
            (
                "Технический английский",
                "Чтение технической документации, профессиональная переписка и интервью",
            ),
            ("Немецкий язык", "Общий немецкий, грамматика и разговорные клубы"),
            ("Китайский язык", "Иероглифика, тональности, базовый разговорный китайский"),
            ("Французский язык", "Грамматика, лексика и базовое общение"),
            ("Испанский язык", "Разговорный испанский и основы грамматики"),
        ],
    },
    "Дизайн": {
        "description": "Продуктовый дизайн, проектирование пользовательских интерфейсов и визуальные коммуникации.",
        "skills": [
            (
                "UI/UX дизайн",
                "Проектирование пользовательского опыта и прототипирование интерфейсов",
            ),
            ("Figma", "Работа с компонентами, Auto Layout, вариантами и дизайн-системами"),
            ("Графический дизайн", "Композиция, типографика, айдентика и брендинг"),
            ("Дизайн-системы", "Создание и поддержка масштабируемых дизайн-систем"),
            ("Веб-дизайн", "Адаптивный дизайн сайтов и посадочных страниц"),
        ],
    },
    "Аналитика данных": {
        "description": "Data Science, машинное обучение, статистический анализ и визуализация данных.",
        "skills": [
            ("Pandas/NumPy", "Обработка, очистка и манипуляция структурированными данными"),
            ("Визуализация данных", "Построение дашбордов, Matplotlib, Seaborn, Tableau/PowerBI"),
            ("Машинное обучение", "Классическое машинное обучение, регрессия, Scikit-learn"),
            ("SQL для анализа данных", "Оконные функции, агрегаты, когортный анализ"),
            ("A/B тестирование", "Дизайн экспериментов, проверка статистических гипотез"),
        ],
    },
}


async def seed_categories_and_skills(session: AsyncSession) -> None:
    """Заполнить базу категорий и навыков, если они еще не созданы."""
    created_categories_count = 0
    created_skills_count = 0

    for cat_name, cat_data in SEED_DATA.items():
        # Проверяем наличие категории
        stmt_cat = select(Category).where(Category.name == cat_name)
        result_cat = await session.execute(stmt_cat)
        category = result_cat.scalar_one_or_none()

        if category is None:
            category = Category(
                name=cat_name,
                description=cat_data["description"],
            )
            session.add(category)
            await session.flush()  # Получаем category.id
            created_categories_count += 1
            print(f"Категория добавлена: {cat_name}")
        else:
            print(f"Категория уже существует: {cat_name}")

        for skill_name, skill_desc in cat_data["skills"]:
            # Проверяем наличие навыка
            stmt_skill = select(SkillTag).where(SkillTag.name == skill_name)
            result_skill = await session.execute(stmt_skill)
            skill = result_skill.scalar_one_or_none()

            if skill is None:
                skill = SkillTag(
                    category_id=category.id,
                    name=skill_name,
                    description=skill_desc,
                    status="active",
                )
                session.add(skill)
                created_skills_count += 1
                print(f"  + Навык добавлен: {skill_name}")
            else:
                # Если навык существует, но не привязан к категории — актуализируем
                if skill.category_id != category.id:
                    skill.category_id = category.id
                print(f"  ~ Навык уже существует: {skill_name}")

    await session.commit()
    print("-" * 50)
    print(
        f"Инициализация завершена. Создано категорий: {created_categories_count}, "
        f"создано навыков: {created_skills_count}."
    )


async def main() -> None:
    print("Начало наполнения базы данных начальными данными (Seed Data)...")
    async with AsyncSessionLocal() as session:
        await seed_categories_and_skills(session)


if __name__ == "__main__":
    asyncio.run(main())
