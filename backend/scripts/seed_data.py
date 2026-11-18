"""Скрипт начального наполнения базы данных (Seed Data).

Заполняет справочники категорий (хабов) и профессиональных навыков,
тестовых пользователей с профилями, демонстрационные публикации и комментарии.
Запуск:
    cd backend && python scripts/seed_data.py
    или
    python backend/scripts/seed_data.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.comment import Comment
    from app.models.hub_post import HubPost
    from app.models.skill_tag import SkillTag
    from app.models.user import User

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


SEED_USERS: list[dict[str, str]] = [
    {
        "email": "alex.python@mentorproof.demo",
        "password": "12345678",
        "role": "user",
        "display_name": "Алексей Соколов",
        "bio": "Backend-разработчик (Python, FastAPI, PostgreSQL). Помогаю с архитектурой API и SQL.",
        "location": "Москва",
    },
    {
        "email": "maria.math@mentorproof.demo",
        "password": "12345678",
        "role": "user",
        "display_name": "Мария Волкова",
        "bio": "Преподаватель высшей математики. Разбираю линейную алгебру, матан и теорвер.",
        "location": "Санкт-Петербург",
    },
    {
        "email": "elena.lang@mentorproof.demo",
        "password": "12345678",
        "role": "user",
        "display_name": "Елена Смирнова",
        "bio": "Преподаватель английского и немецкого языков. Готовлю к тех-интервью.",
        "location": "Казань",
    },
    {
        "email": "dmitry.design@mentorproof.demo",
        "password": "12345678",
        "role": "user",
        "display_name": "Дмитрий Орлов",
        "bio": "Продуктовый и UI/UX дизайнер. Делаю дизайн-системы в Figma и провожу ревью.",
        "location": "Новосибирск",
    },
    {
        "email": "ivan.data@mentorproof.demo",
        "password": "12345678",
        "role": "user",
        "display_name": "Иван Кузнецов",
        "bio": "Data Analyst и ML Engineer. Практика Pandas, A/B-тестов и классического ML.",
        "location": "Екатеринбург",
    },
]

SEED_POSTS: list[dict[str, str]] = [
    {
        "author_email": "alex.python@mentorproof.demo",
        "category": "Программирование",
        "skill": "Python",
        "title": "Как правильно обрабатывать ошибки в asyncio.TaskGroup и asyncio.gather?",
        "content": (
            "Разбираю переход с asyncio.gather на asyncio.TaskGroup в Python 3.12. "
            "Интересует, в каких сценариях лучше использовать ExceptionGroup, а где "
            "удобнее gather(return_exceptions=True), чтобы падение одной корутины "
            "не отменяло остальные задачи."
        ),
    },
    {
        "author_email": "ivan.data@mentorproof.demo",
        "category": "Программирование",
        "skill": "SQL",
        "title": "Оптимизация медленного JOIN по таблице событий в PostgreSQL",
        "content": (
            "Есть таблица событий на 20 млн строк и справочник пользователей. Запрос с "
            "фильтром по дате и сортировкой уходит в Seq Scan. Поможет ли составной "
            "индекс (category_id, created_at) или лучше переписать через CTE и подзапрос?"
        ),
    },
    {
        "author_email": "alex.python@mentorproof.demo",
        "category": "Программирование",
        "skill": "Алгоритмы и структуры данных",
        "title": "Поиск цикла в ориентированном графе: три цвета DFS против Кана",
        "content": (
            "Готовлюсь к алгоритмическому собеседованию и сравниваю два подхода к "
            "проверке графа зависимостей на ацикличность (DAG). В каких случаях алгоритм "
            "Кана (топологическая сортировка через степени входа) оказывается нагляднее DFS?"
        ),
    },
    {
        "author_email": "maria.math@mentorproof.demo",
        "category": "Математика",
        "skill": "Линейная алгебра",
        "title": "Геометрический смысл собственных значений и SVD-разложения",
        "content": (
            "Многие запоминают формулу A*v = lambda*v механически, но теряются при "
            "переходе к сингулярному разложению (SVD). Давайте разберём на примере "
            "преобразования единичной окружности в эллипс: куда переходят главные оси?"
        ),
    },
    {
        "author_email": "maria.math@mentorproof.demo",
        "category": "Математика",
        "skill": "Теория вероятностей",
        "title": "Разбор задачи по формуле Байеса: ложноположительные тесты",
        "content": (
            "Классическая задача: точность теста 99%, а доля явления в популяции — 0.5%. "
            "Почему при положительном результате реальная вероятность оказывается ниже 35%? "
            "Предлагаю обсудить интуитивное объяснение через дерево вероятностей."
        ),
    },
    {
        "author_email": "elena.lang@mentorproof.demo",
        "category": "Иностранные языки",
        "skill": "Английский (разговорный)",
        "title": "Как преодолеть языковой барьер за 15 минут практики в день",
        "content": (
            "Частая проблема на уровне B1–B2: человек хорошо читает документацию, но "
            "зависает в живом диалоге. Делюсь техникой shadowing и форматом коротких "
            "созвонов с взаимным фидбеком без страха ошибиться в грамматике."
        ),
    },
    {
        "author_email": "elena.lang@mentorproof.demo",
        "category": "Иностранные языки",
        "skill": "Технический английский",
        "title": "Полезные фразы для System Design и Code Review на английском",
        "content": (
            "Собрала шпаргалку выражений для мягкого и конструктивного код-ревью: "
            "как предложить рефакторинг (Have you considered...), уточнить краевые случаи "
            "и аргументировать выбор архитектуры на созвоне с командой."
        ),
    },
    {
        "author_email": "dmitry.design@mentorproof.demo",
        "category": "Дизайн",
        "skill": "Figma",
        "title": "Как структурировать токены и Variables в дизайн-системе Figma",
        "content": (
            "Переводим проект на светлую и тёмную тему через Figma Variables. "
            "Обсуждаем двухуровневую схему: базовые палитры (primitives) и семантические "
            "токены (bg-primary, text-muted). Как вы называете токены для состояний hover?"
        ),
    },
    {
        "author_email": "dmitry.design@mentorproof.demo",
        "category": "Дизайн",
        "skill": "UI/UX дизайн",
        "title": "Типичные ошибки первого экрана и онбординга в веб-сервисах",
        "content": (
            "Разобрал 10 учебных проектов: чаще всего перегружают первый экран формой "
            "из 8 полей или прячут основное действие под тремя кликами. Готов провести "
            "взаимный разбор макетов — присылайте ссылки или описывайте сценарий."
        ),
    },
    {
        "author_email": "ivan.data@mentorproof.demo",
        "category": "Аналитика данных",
        "skill": "Машинное обучение",
        "title": "Как бороться с переобучением на табличных данных малого объёма",
        "content": (
            "Есть датасет на 1200 строк с 40 признаками. Градиентный бустинг сразу даёт "
            "0.98 на трейне и 0.71 на кросс-валидации. Какие техники регуляризации и "
            "отбора признаков лучше работают в вашей практике?"
        ),
    },
]

SEED_COMMENTS: list[dict[str, str | None]] = [
    {
        "key": "py_1",
        "post_title": "Как правильно обрабатывать ошибки в asyncio.TaskGroup и asyncio.gather?",
        "author_email": "ivan.data@mentorproof.demo",
        "parent_key": None,
        "content": (
            "Для независимых внешних запросов я чаще оставляю gather(return_exceptions=True), "
            "чтобы один таймаут не ронял весь батч. А TaskGroup отлично подходит для связанных "
            "задач, где без одной остальной результат не имеет смысла."
        ),
    },
    {
        "key": "py_2",
        "post_title": "Как правильно обрабатывать ошибки в asyncio.TaskGroup и asyncio.gather?",
        "author_email": "alex.python@mentorproof.demo",
        "parent_key": "py_1",
        "content": (
            "Согласен! И ещё с TaskGroup очень удобно использовать синтаксис except* "
            "для раздельной обработки сетевых ошибок и ошибок валидации."
        ),
    },
    {
        "key": "sql_1",
        "post_title": "Оптимизация медленного JOIN по таблице событий в PostgreSQL",
        "author_email": "alex.python@mentorproof.demo",
        "parent_key": None,
        "content": (
            "Если в WHERE есть равенство по category_id и диапазон/сортировка по created_at, "
            "составной индекс (category_id, created_at DESC) обычно решает проблему. "
            "Покажите вывод EXPLAIN ANALYZE, если есть под рукой."
        ),
    },
    {
        "key": "sql_2",
        "post_title": "Оптимизация медленного JOIN по таблице событий в PostgreSQL",
        "author_email": "ivan.data@mentorproof.demo",
        "parent_key": "sql_1",
        "content": (
            "Спасибо! После добавления составного индекса и сужения выборки до JOIN "
            "время выполнения упало с 2.4 секунды до 18 мс."
        ),
    },
    {
        "key": "math_1",
        "post_title": "Геометрический смысл собственных значений и SVD-разложения",
        "author_email": "ivan.data@mentorproof.demo",
        "parent_key": None,
        "content": (
            "Очень наглядная аналогия с эллипсом! В ML на этом держится PCA: "
            "сингулярные значения показывают дисперсию вдоль главных компонент."
        ),
    },
    {
        "key": "math_2",
        "post_title": "Геометрический смысл собственных значений и SVD-разложения",
        "author_email": "maria.math@mentorproof.demo",
        "parent_key": "math_1",
        "content": (
            "Да, именно так. Если матрица ковариаций симметрична, её собственные векторы "
            "ортогональны, и SVD по сути совпадает со спектральным разложением."
        ),
    },
    {
        "key": "eng_1",
        "post_title": "Полезные фразы для System Design и Code Review на английском",
        "author_email": "alex.python@mentorproof.demo",
        "parent_key": None,
        "content": (
            "Очень выручает формулировка 'Nit: ...' для мелких стилевых замечаний, "
            "чтобы автор PR понимал, что это не блокер."
        ),
    },
    {
        "key": "eng_2",
        "post_title": "Полезные фразы для System Design и Code Review на английском",
        "author_email": "dmitry.design@mentorproof.demo",
        "parent_key": None,
        "content": (
            "А в дизайн-ревью отлично работает 'What if we try...' — снимает защитную "
            "реакцию и переводит обсуждение в совместный поиск решения."
        ),
    },
    {
        "key": "eng_3",
        "post_title": "Полезные фразы для System Design и Code Review на английском",
        "author_email": "elena.lang@mentorproof.demo",
        "parent_key": "eng_1",
        "content": (
            "Отличное дополнение! 'Nit:' и 'Non-blocking:' — мастхэв в любом "
            "международном репозитории."
        ),
    },
    {
        "key": "ml_1",
        "post_title": "Как бороться с переобучением на табличных данных малого объёма",
        "author_email": "maria.math@mentorproof.demo",
        "parent_key": None,
        "content": (
            "На 1200 строках часто лучше начать с логистической регрессии с L1/L2 "
            "регуляризацией или сильно ограничить глубину деревьев (max_depth=3, "
            "min_child_samples=30) и использовать StratifiedKFold."
        ),
    },
    {
        "key": "ml_2",
        "post_title": "Как бороться с переобучением на табличных данных малого объёма",
        "author_email": "ivan.data@mentorproof.demo",
        "parent_key": "ml_1",
        "content": (
            "Попробовал Ridge + отбор топ-12 фичей по permutation importance: "
            "разрыв между трейном и валидацией сократился почти до нуля (0.81 vs 0.79)."
        ),
    },
]


async def seed_categories_and_skills(
    session: AsyncSession,
) -> tuple[dict[str, Category], dict[str, SkillTag]]:
    """Заполнить базу категорий и навыков, если они еще не созданы."""
    from app.models.category import Category
    from app.models.skill_tag import SkillTag

    created_categories_count = 0
    created_skills_count = 0
    categories_map: dict[str, Category] = {}
    skills_map: dict[str, SkillTag] = {}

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

        categories_map[cat_name] = category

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
                await session.flush()
                created_skills_count += 1
                print(f"  + Навык добавлен: {skill_name}")
            else:
                # Если навык существует, но не привязан к категории — актуализируем
                if skill.category_id != category.id:
                    skill.category_id = category.id
                print(f"  ~ Навык уже существует: {skill_name}")

            skills_map[skill_name] = skill

    print("-" * 50)
    print(
        f"Справочники готовы. Создано категорий: {created_categories_count}, "
        f"создано навыков: {created_skills_count}."
    )
    return categories_map, skills_map


async def seed_users(session: AsyncSession) -> dict[str, User]:
    """Заполнить базу тестовыми пользователями и их профилями."""
    from app.core.security import hash_password
    from app.models.profile import Profile
    from app.models.user import User

    created_users_count = 0
    users_map: dict[str, User] = {}

    for user_data in SEED_USERS:
        stmt = select(User).where(User.email == user_data["email"])
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                email=user_data["email"],
                password_hash=hash_password(user_data["password"]),
                role=user_data["role"],
                status="active",
            )
            session.add(user)
            await session.flush()

            profile = Profile(
                user_id=user.id,
                display_name=user_data["display_name"],
                bio=user_data["bio"],
                location=user_data["location"],
            )
            session.add(profile)
            await session.flush()
            created_users_count += 1
            print(f"Пользователь добавлен: {user_data['email']}")
        else:
            stmt_profile = select(Profile).where(Profile.user_id == user.id)
            profile_res = await session.execute(stmt_profile)
            if profile_res.scalar_one_or_none() is None:
                session.add(
                    Profile(
                        user_id=user.id,
                        display_name=user_data["display_name"],
                        bio=user_data["bio"],
                        location=user_data["location"],
                    )
                )
                await session.flush()
            print(f"Пользователь уже существует: {user_data['email']}")

        users_map[user_data["email"]] = user

    print("-" * 50)
    print(f"Пользователи готовы. Создано пользователей: {created_users_count}.")
    return users_map


async def seed_posts(
    session: AsyncSession,
    users_map: dict[str, User],
    categories_map: dict[str, Category],
    skills_map: dict[str, SkillTag],
) -> dict[str, HubPost]:
    """Заполнить базу демонстрационными публикациями в хабах."""
    from app.models.hub_post import HubPost

    created_posts_count = 0
    posts_map: dict[str, HubPost] = {}

    for post_data in SEED_POSTS:
        author = users_map[post_data["author_email"]]
        category = categories_map[post_data["category"]]
        skill = skills_map.get(post_data["skill"])

        stmt = select(HubPost).where(
            HubPost.author_id == author.id,
            HubPost.title == post_data["title"],
        )
        result = await session.execute(stmt)
        post = result.scalar_one_or_none()

        if post is None:
            post = HubPost(
                author_id=author.id,
                category_id=category.id,
                skill_id=skill.id if skill is not None else None,
                title=post_data["title"],
                content=post_data["content"],
                status="published",
            )
            session.add(post)
            await session.flush()
            created_posts_count += 1
            print(f"Публикация добавлена: {post_data['title']}")
        else:
            print(f"Публикация уже существует: {post_data['title']}")

        posts_map[post_data["title"]] = post

    print("-" * 50)
    print(f"Публикации готовы. Создано публикаций: {created_posts_count}.")
    return posts_map


async def seed_comments(
    session: AsyncSession,
    posts_map: dict[str, HubPost],
    users_map: dict[str, User],
) -> dict[str, Comment]:
    """Заполнить базу стартовыми комментариями и вложенными ответами."""
    from app.models.comment import Comment

    created_comments_count = 0
    comments_by_key: dict[str, Comment] = {}

    for item in SEED_COMMENTS:
        key = item["key"]
        post_title = item["post_title"]
        author_email = item["author_email"]
        content = item["content"]
        parent_key = item["parent_key"]

        if key is None or post_title is None or author_email is None or content is None:
            continue

        post = posts_map[post_title]
        author = users_map[author_email]
        parent_comment = comments_by_key[parent_key] if parent_key is not None else None

        stmt = select(Comment).where(
            Comment.post_id == post.id,
            Comment.author_id == author.id,
            Comment.content == content,
        )
        result = await session.execute(stmt)
        comment = result.scalar_one_or_none()

        if comment is None:
            comment = Comment(
                post_id=post.id,
                author_id=author.id,
                parent_id=parent_comment.id if parent_comment is not None else None,
                content=content,
                status="published",
            )
            session.add(comment)
            await session.flush()
            created_comments_count += 1
            print(f"  + Комментарий добавлен ({key}) к посту: {post_title[:40]}...")
        else:
            print(f"  ~ Комментарий уже существует ({key})")

        comments_by_key[key] = comment

    print("-" * 50)
    print(f"Комментарии готовы. Создано комментариев: {created_comments_count}.")
    return comments_by_key


async def seed_all(session: AsyncSession) -> None:
    """Полностью наполнить базу начальными данными и зафиксировать транзакцию."""
    categories_map, skills_map = await seed_categories_and_skills(session)
    users_map = await seed_users(session)
    posts_map = await seed_posts(session, users_map, categories_map, skills_map)
    await seed_comments(session, posts_map, users_map)
    await session.commit()
    print("Инициализация всех начальных данных завершена успешно.")


async def main() -> None:
    backend_dir = Path(__file__).resolve().parent.parent
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))

    from app.core.database import AsyncSessionLocal

    print("Начало наполнения базы данных начальными данными (Seed Data)...")
    async with AsyncSessionLocal() as session:
        await seed_all(session)


if __name__ == "__main__":
    asyncio.run(main())
