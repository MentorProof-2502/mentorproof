"""Скрипт начального наполнения базы данных (Seed Data).

Заполняет справочники категорий (хабов), профессиональных навыков,
демонстрационных пользователей и стартовых публикаций.

Скрипт идемпотентен: повторный запуск не создаёт дубликаты.

Запуск:
    cd backend && python scripts/seed_data.py
    или
    make seed
"""

import asyncio
import os
import sys
from pathlib import Path

# Добавляем корневую директорию backend в sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

from app.core.database import AsyncSessionLocal  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.models.category import Category  # noqa: E402
from app.models.hub_post import HubPost  # noqa: E402
from app.models.profile import Profile  # noqa: E402
from app.models.skill_tag import SkillTag  # noqa: E402
from app.models.user import User  # noqa: E402

DEMO_PASSWORD = os.getenv("SEED_DEMO_PASSWORD", "mentorproof-demo")

CATEGORIES: dict[str, dict] = {
    "Программирование": {
        "description": "Разработка программного обеспечения, алгоритмы, веб-технологии и базы данных.",
        "skills": [
            ("Python", "Разработка на Python, скрипты, бэкенд и автоматизация"),
            ("JavaScript", "Разработка веб-приложений на JavaScript/TypeScript"),
            ("SQL", "Реляционные базы данных, сложные запросы и проектирование схем"),
            ("C++", "Системное и высокопроизводительное программирование"),
            ("Алгоритмы и структуры данных", "Теория алгоритмов и оценка сложности"),
            ("Веб-разработка", "Веб-приложения, API и архитектура клиент-сервер"),
            ("Go", "Микросервисная разработка на Golang"),
            ("Docker", "Контейнеризация и оркестрация приложений"),
            ("Git", "Контроль версий, ветвление и командная работа"),
        ],
    },
    "Математика": {
        "description": "Фундаментальная и прикладная математика для анализа данных и алгоритмов.",
        "skills": [
            ("Линейная алгебра", "Векторные пространства, матрицы и разложения"),
            ("Дискретная математика", "Теория графов, комбинаторика и логика"),
            ("Математический анализ", "Дифференциальное и интегральное исчисление"),
            ("Теория вероятностей", "Случайные величины, распределения и статистика"),
            ("Дифференциальные уравнения", "ОДУ, численные методы и моделирование"),
        ],
    },
    "Иностранные языки": {
        "description": "Иностранные языки, грамматика, разговорная практика и технический перевод.",
        "skills": [
            ("Английский (разговорный)", "Свободное общение и преодоление языкового барьера"),
            ("Технический английский", "Документация, переписка и интервью"),
            ("Немецкий язык", "Общий немецкий, грамматика и разговорные клубы"),
            ("Китайский язык", "Иероглифика, тональности и базовый разговорный"),
            ("Французский язык", "Грамматика, лексика и базовое общение"),
            ("Испанский язык", "Разговорный испанский и основы грамматики"),
        ],
    },
    "Дизайн": {
        "description": "Продуктовый дизайн, интерфейсы и визуальные коммуникации.",
        "skills": [
            ("UI/UX дизайн", "Пользовательский опыт и прототипирование интерфейсов"),
            ("Figma", "Компоненты, Auto Layout и дизайн-системы"),
            ("Графический дизайн", "Композиция, типографика и брендинг"),
            ("Дизайн-системы", "Создание и поддержка масштабируемых дизайн-систем"),
            ("Веб-дизайн", "Адаптивные сайты и посадочные страницы"),
        ],
    },
    "Аналитика данных": {
        "description": "Data Science, машинное обучение и визуализация данных.",
        "skills": [
            ("Pandas/NumPy", "Обработка и анализ структурированных данных"),
            ("Визуализация данных", "Дашборды, Matplotlib, Seaborn и BI-инструменты"),
            ("Машинное обучение", "Классическое ML, регрессия и Scikit-learn"),
            ("SQL для анализа данных", "Оконные функции, агрегаты и когортный анализ"),
            ("A/B тестирование", "Дизайн экспериментов и проверка гипотез"),
        ],
    },
}

DEMO_USERS: list[dict[str, str]] = [
    {
        "email": "anna.smirnova@mentorproof.local",
        "display_name": "Анна Смирнова",
        "bio": "Backend-разработчица, менторю Python и помогаю с первыми pet-проектами.",
        "location": "Санкт-Петербург",
    },
    {
        "email": "mikhail.orlov@mentorproof.local",
        "display_name": "Михаил Орлов",
        "bio": "Аналитик данных. Люблю SQL, эксперименты и понятные дашборды.",
        "location": "Москва",
    },
    {
        "email": "darya.kotova@mentorproof.local",
        "display_name": "Дарья Котова",
        "bio": "Продуктовый дизайнер. Помогаю собрать портфолио и защитить решения.",
        "location": "Казань",
    },
]

POSTS: list[dict[str, str]] = [
    {
        "author": "anna.smirnova@mentorproof.local",
        "category": "Программирование",
        "title": "С чего начать первый pet-проект на Python",
        "content": (
            "Главная ошибка новичка — пытаться сразу сделать «второй GitHub». "
            "Начните с маленькой задачи, которую решаете каждый день: трекер привычек, "
            "парсер расписания или бот для напоминаний. Сначала сделайте минимальную "
            "рабочую версию, а потом добавляйте тесты и красивый интерфейс."
        ),
    },
    {
        "author": "anna.smirnova@mentorproof.local",
        "category": "Иностранные языки",
        "title": "Как перестать бояться говорить на английском",
        "content": (
            "Языковой барьер редко связан с грамматикой. Чаще мешает страх выглядеть "
            "глупо. Попробуйте формат коротких созвонов по 15 минут на одну тему: "
            "без оценок, без конспектов и без переключения на русский. Регулярность "
            "важнее длительности."
        ),
    },
    {
        "author": "mikhail.orlov@mentorproof.local",
        "category": "Аналитика данных",
        "title": "SQL для аналитика: что действительно нужно знать",
        "content": (
            "Не нужно учить все конструкции сразу. Для старта хватит JOIN, GROUP BY, "
            "оконных функций и понимания, как устроены индексы. Дальше практика: "
            "берите открытые датасеты и отвечайте на реальные вопросы — например, "
            "какие категории товаров растут быстрее остальных."
        ),
    },
    {
        "author": "mikhail.orlov@mentorproof.local",
        "category": "Математика",
        "title": "Зачем аналитику математика, если есть готовые библиотеки",
        "content": (
            "Библиотеки считают, но не выбирают метод и не объясняют результат. "
            "Базовая статистика помогает понять, почему A/B-тест показал именно такой "
            "эффект и можно ли ему верить. Начните с теории вероятностей и проверки "
            "гипотез, а затем переходите к ML."
        ),
    },
    {
        "author": "darya.kotova@mentorproof.local",
        "category": "Дизайн",
        "title": "Портфолио без коммерческого опыта: с чего собрать кейсы",
        "content": (
            "Работодателю важно не количество экранов, а ход мысли. Возьмите знакомый "
            "сервис и переработайте один сценарий: покажите исследование, гипотезы, "
            "прототип и проверку. Три глубоких кейса сильнее десяти картинок без "
            "контекста."
        ),
    },
    {
        "author": "darya.kotova@mentorproof.local",
        "category": "Программирование",
        "title": "Дизайнеру полезно понимать код: три причины",
        "content": (
            "Понимание HTML/CSS и ограничений разработки делает макеты реалистичнее. "
            "Вы начинаете говорить с командой на одном языке, точнее оцениваете "
            "сложность и реже спорите из-за отступов в четыре пикселя."
        ),
    },
]


async def _get_or_create_category(
    session: AsyncSession,
    name: str,
    description: str,
) -> tuple[Category, bool]:
    category = (
        await session.execute(select(Category).where(Category.name == name))
    ).scalar_one_or_none()

    if category is not None:
        return category, False

    category = Category(name=name, description=description)
    session.add(category)
    await session.flush()
    return category, True


async def _get_or_create_skill(
    session: AsyncSession,
    category: Category,
    name: str,
    description: str,
) -> tuple[SkillTag, bool]:
    skill = (
        await session.execute(select(SkillTag).where(SkillTag.name == name))
    ).scalar_one_or_none()

    if skill is not None:
        if skill.category_id != category.id:
            skill.category_id = category.id
        return skill, False

    skill = SkillTag(
        category_id=category.id,
        name=name,
        description=description,
        status="active",
    )
    session.add(skill)
    await session.flush()
    return skill, True


async def _get_or_create_user(
    session: AsyncSession,
    data: dict[str, str],
) -> tuple[User, bool]:
    email = data["email"].lower()
    user = (await session.execute(select(User).where(User.email == email))).scalar_one_or_none()

    if user is not None:
        return user, False

    user = User(
        email=email,
        password_hash=hash_password(DEMO_PASSWORD),
        role="user",
        status="active",
    )
    session.add(user)
    await session.flush()

    session.add(
        Profile(
            user_id=user.id,
            display_name=data["display_name"],
            bio=data["bio"],
            location=data["location"],
        )
    )
    await session.flush()
    return user, True


async def _get_or_create_post(
    session: AsyncSession,
    data: dict[str, str],
    users: dict[str, User],
    categories: dict[str, Category],
) -> tuple[HubPost, bool]:
    author = users[data["author"]]
    category = categories[data["category"]]

    post = (
        await session.execute(
            select(HubPost).where(
                HubPost.title == data["title"],
                HubPost.category_id == category.id,
            )
        )
    ).scalar_one_or_none()

    if post is not None:
        return post, False

    post = HubPost(
        user_id=author.id,
        category_id=category.id,
        title=data["title"],
        content=data["content"],
        status="published",
    )
    session.add(post)
    await session.flush()
    return post, True


async def seed_all(session: AsyncSession) -> dict[str, int]:
    """Заполнить базу стартовыми данными, если записей ещё нет."""
    categories: dict[str, Category] = {}
    users: dict[str, User] = {}

    created = {
        "categories": 0,
        "skills": 0,
        "users": 0,
        "posts": 0,
    }

    for category_name, category_data in CATEGORIES.items():
        category, category_created = await _get_or_create_category(
            session,
            category_name,
            category_data["description"],
        )
        categories[category_name] = category
        created["categories"] += int(category_created)

        for skill_name, skill_description in category_data["skills"]:
            _, skill_created = await _get_or_create_skill(
                session,
                category,
                skill_name,
                skill_description,
            )
            created["skills"] += int(skill_created)

    for user_data in DEMO_USERS:
        user, user_created = await _get_or_create_user(session, user_data)
        users[user_data["email"]] = user
        created["users"] += int(user_created)

    for post_data in POSTS:
        _, post_created = await _get_or_create_post(
            session,
            post_data,
            users,
            categories,
        )
        created["posts"] += int(post_created)

    await session.commit()
    return created


async def main() -> None:
    print("Наполнение базы данных начальными данными (Seed Data)...")
    async with AsyncSessionLocal() as session:
        created = await seed_all(session)

    print("-" * 50)
    print(
        "Инициализация завершена. "
        f"Создано категорий: {created['categories']}, "
        f"навыков: {created['skills']}, "
        f"пользователей: {created['users']}, "
        f"публикаций: {created['posts']}."
    )
    print(f"Пароль демо-пользователей: {DEMO_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
