export const categories = [
  { id: "all", name: "Все хабы" },
  { id: "programming", name: "Программирование" },
  { id: "design", name: "Дизайн" },
  { id: "languages", name: "Языки" },
  { id: "analytics", name: "Аналитика" },
  { id: "math", name: "Математика" },
];

export const posts = [
  {
    id: "post-ux-interview",
    categoryId: "design",
    category: "Дизайн",
    skill: "UX-исследования",
    author: "Ксения Миронова",
    initials: "КМ",
    role: "Продуктовый дизайнер",
    time: "2 часа назад",
    title: "Как вы проводите первые 15 минут UX-интервью?",
    excerpt:
      "Готовлюсь к первому самостоятельному исследованию. Как создать спокойную атмосферу и не подсказывать человеку «правильные» ответы?",
    comments: 12,
    tone: "clay",
  },
  {
    id: "post-js-closures",
    categoryId: "programming",
    category: "Программирование",
    skill: "JavaScript",
    author: "Роман Белый",
    initials: "РБ",
    role: "Frontend-разработчик",
    time: "4 часа назад",
    title: "Разобрался с замыканиями в JavaScript — делюсь",
    excerpt:
      "Собрал короткую визуальную шпаргалку с примерами. Будет полезно тем, кто только начинает и хочет уложить тему в голове.",
    comments: 8,
    tone: "blue",
  },
  {
    id: "post-english-practice",
    categoryId: "languages",
    category: "Языки",
    skill: "Разговорный английский",
    author: "Алина Соколова",
    initials: "АС",
    role: "Преподаватель английского",
    time: "вчера",
    title: "Ищу партнёра для короткой разговорной практики",
    excerpt:
      "Предлагаю созвониться на 30 минут: половину времени говорим о путешествиях, вторую половину разбираем ошибки друг друга.",
    comments: 19,
    tone: "gold",
  },
  {
    id: "post-sql-first-query",
    categoryId: "analytics",
    category: "Аналитика",
    skill: "SQL",
    author: "Илья Морозов",
    initials: "ИМ",
    role: "Аналитик данных",
    time: "вчера",
    title: "Почему LEFT JOIN иногда увеличивает число строк?",
    excerpt:
      "Понимаю идею соединения таблиц, но путаюсь, когда справа несколько совпадений. Буду благодарен за наглядный пример.",
    comments: 7,
    tone: "mint",
  },
  {
    id: "post-linear-algebra",
    categoryId: "math",
    category: "Математика",
    skill: "Линейная алгебра",
    author: "Софья Левина",
    initials: "СЛ",
    role: "Студентка",
    time: "2 дня назад",
    title: "Хочу понять собственные векторы без заучивания",
    excerpt:
      "Есть ли хорошая геометрическая аналогия, которая помогает увидеть смысл собственных значений и векторов?",
    comments: 14,
    tone: "violet",
  },
];

export const popularSkills = ["Python", "Figma", "Английский", "SQL", "Алгоритмы"];
