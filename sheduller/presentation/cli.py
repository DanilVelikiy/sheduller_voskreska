import argparse
from datetime import datetime
from typing import Tuple

class CommandLineInterface:
    """Command-line interface for user interaction."""
    
    @staticmethod
    def parse_arguments() -> Tuple[str, datetime, datetime]:
        """
        Parse command-line arguments.
        
        Returns:
            Tuple of (filename, start_date, end_date)
        """
        parser = argparse.ArgumentParser(description='Sheduller - Распределение учителей по воскресеньям')
        parser.add_argument(
            '--file', 
            type=str, 
            default='voskreska.xlsx',
            help='Путь к файлу Excel с данными учителей'
        )
        parser.add_argument(
            '--start-date', 
            type=str, 
            default='2026-01-18',
            help='Дата начала (ГГГГ-ММ-ДД)'
        )
        parser.add_argument(
            '--end-date', 
            type=str, 
            default='2026-06-28',
            help='Дата окончания (ГГГГ-ММ-ДД)'
        )
        
        args = parser.parse_args()
        
        # Parse dates
        start_date = datetime.strptime(args.start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(args.end_date, '%Y-%m-%d').date()
        
        return args.file, start_date, end_date
    
    @staticmethod
    def print_welcome_message():
        """Print welcome message."""
        print("Sheduller - Распределение учителей по воскресеньям")
        print("=" * 50)
    
    @staticmethod
    def print_schedule_info(num_dates: int):
        """Print schedule information."""
        print(f"Создание расписания для {num_dates} воскресений")
        print(f"Время: 10:00-11:00, Кабинет: 315")