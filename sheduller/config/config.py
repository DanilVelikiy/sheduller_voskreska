from datetime import date, time

class Config:
    """Configuration settings for the Sheduller application."""
    
    # Schedule settings
    DEFAULT_START_DATE = date(2026, 1, 18)
    DEFAULT_END_DATE = date(2026, 6, 28)
    DEFAULT_DAYS_OF_WEEK = [6]  # Sunday
    DEFAULT_TIME = time(10, 0)
    DEFAULT_ROOM = "315"
    
    # Formatting settings
    TEACHER_ROLE = "учитель"
    ASSISTANT_ROLE = "помошник"
    TEACHER_ABBREVIATION = "У"
    ASSISTANT_ABBREVIATION = "П"
    TEACHER_COLOR = "00FF00"  # Green
    ASSISTANT_COLOR = "FFA500"  # Orange
    
    # Constraint settings
    DEFAULT_MIN_TEACHERS_PER_DATE = 2
    
    # Special dates
    SPECIAL_DATES = {
        date(2026, 1, 18): {
            'required_teacher': 'Даня',
            'min_teachers': 2
        }
    }
    
    # File settings
    DEFAULT_INPUT_FILE = "voskreska.xlsx"
    TEACHERS_SHEET_NAME = "teachers"
    SCHEDULE_SHEET_NAME = "sheduller"
    UNAVAILABLE_DATE_COLUMNS = 10