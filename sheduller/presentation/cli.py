import argparse
from datetime import date, datetime
from typing import Tuple
from ..config.config import Config

class CommandLineInterface:
    """Command-line interface for user interaction."""
    
    @staticmethod
    def parse_arguments() -> Tuple[str, date, date]:
        """
        Parse command-line arguments.
        
        Returns:
            Tuple of (output_filename, start_date, end_date)
        """
        parser = argparse.ArgumentParser(description='Sheduller - Распределение учителей по воскресеньям')
        parser.add_argument(
            '--output-file',
            type=str,
            default=Config.DEFAULT_OUTPUT_FILE,
            help='Путь к выходному файлу Excel с расписанием'
        )
        parser.add_argument(
            '--start-date', 
            type=str, 
            default=Config.DEFAULT_START_DATE.strftime(Config.DATE_FORMAT),
            help=f'Дата начала (формат: {Config.DATE_FORMAT})'
        )
        parser.add_argument(
            '--end-date', 
            type=str, 
            default=Config.DEFAULT_END_DATE.strftime(Config.DATE_FORMAT),
            help=f'Дата окончания (формат: {Config.DATE_FORMAT})'
        )
        
        args = parser.parse_args()
        
        # Parse dates using the configured date format
        start_date = datetime.strptime(args.start_date, Config.DATE_FORMAT).date()
        end_date = datetime.strptime(args.end_date, Config.DATE_FORMAT).date()
        
        return args.output_file, start_date, end_date
    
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