from datetime import date, time

class Config:
    """Configuration settings for the Sheduller application."""
    
    # Schedule settings
    # Даты указываются как объекты date(год, месяц, день),
    # т.е. в формате ГГГГ-ММ-ДД (ISO 8601), например date(2026, 9, 20) = 2026-09-20.
    DEFAULT_START_DATE = date(2026, 9, 27)
    DEFAULT_END_DATE = date(2026, 12, 27)
    DEFAULT_DAYS_OF_WEEK = [6]  # Sunday
    DEFAULT_TIME = time(10, 0)
    DEFAULT_ROOM = "315"
    
    # Date format for CLI arguments (--start-date / --end-date):
    # %Y - год (4 цифры), %m - месяц, %d - день.
    DATE_FORMAT = "%Y-%m-%d"
    
    # Formatting settings
    TEACHER_ROLE = "учитель"
    ASSISTANT_ROLE = "помошник"
    TEACHER_ABBREVIATION = "У"
    ASSISTANT_ABBREVIATION = "П"
    TEACHER_COLOR = "00FF00"  # Green
    ASSISTANT_COLOR = "FFA500"  # Orange
    
    # Constraint settings
    DEFAULT_MIN_TEACHERS_PER_DATE = 2
    
    # Teachers
    # Список учителей задаётся в конфиге. Каждый учитель — словарь:
    #   name              - имя (обязательно)
    #   roles             - допустимые роли: "учитель" и/или "помошник".
    #                       По умолчанию разрешены обе роли. Если человек может быть
    #                       только помощником, укажите roles=["помошник"].
    #   unavailable_dates - даты (объекты date), когда учитель недоступен.
    #                       На эти даты он не будет назначен ни в какой роли.
    TEACHERS = [
        {
            "name": "Саша",
            "roles": ["учитель", "помошник"],
            "unavailable_dates": [date(2026, 10, 4), date(2026, 11, 1), date(2026, 12, 13)],
        },
        {
            "name": "Андрей",
            "roles": ["учитель", "помошник"],
            "unavailable_dates": [date(2026, 9, 27), date(2026, 10, 25), date(2026, 11, 22), date(2026, 12, 20)],
        },
        {
            "name": "Людмила",
            "roles": ["учитель", "помошник"],
        },
        {
            "name": "Даня",
            "roles": ["учитель", "помошник"],
        },
        {
            "name": "Натали",
            "roles": ["учитель", "помошник"],
        },
        {
            "name": "Илья",
            "roles": ["помошник"],
            "unavailable_dates": [date(2026, 9, 27), date(2026, 10, 4)],
        },
        {
            "name": "Карина",
            "roles": ["учитель", "помошник"],
        },
        # Пример: учитель, который может быть только помощником
        # {
        #     "name": "Петя",
        #     "roles": ["помошник"],
        # },
    ]
    
    # Special dates
    # Для особых дат можно задать обязательного учителя (required_teacher)
    # и минимальное число участников (min_teachers).
    SPECIAL_DATES = {
        date(2026, 9, 27): {
            'required_teacher': 'Людмила',
            'min_teachers': 2
        }
    }
    
    # File settings
    DEFAULT_OUTPUT_FILE = "voskreska_out.xlsx"
    SCHEDULE_SHEET_NAME = "sheduller"