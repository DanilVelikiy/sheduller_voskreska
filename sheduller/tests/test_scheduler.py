"""Unit tests for schedule balancing.

Run with:
    ./venv/bin/python -m unittest sheduller.tests.test_scheduler
"""
import unittest
from datetime import date

from ..models.teacher import Teacher
from ..models.constraints import ScheduleConstraints
from ..core.scheduler import ScheduleGenerator
from ..config.config import Config

TEACHER_ROLE = Config.TEACHER_ROLE
ASSISTANT_ROLE = Config.ASSISTANT_ROLE


class SchedulerBalancingTest(unittest.TestCase):
    """Tests that the scheduler produces a balanced workload."""

    def _build_teachers(self, entries):
        """Build teachers and constraints from config-style entries."""
        teachers = []
        constraints = ScheduleConstraints()
        for entry in entries:
            teacher = Teacher(
                name=entry["name"],
                unavailable_dates=entry.get("unavailable_dates", []),
                allowed_roles=entry.get("roles", [TEACHER_ROLE, ASSISTANT_ROLE]),
            )
            teachers.append(teacher)
            constraints.unavailable_dates[teacher.name] = teacher.unavailable_dates
        return teachers, constraints

    def _counts(self, schedule, teacher_names):
        """Return per-teacher dicts of teacher/assistant/total counts."""
        teacher_counts, assistant_counts, total_counts = {}, {}, {}
        for name in teacher_names:
            t = schedule.get_teacher_count(name, TEACHER_ROLE)
            a = schedule.get_teacher_count(name, ASSISTANT_ROLE)
            teacher_counts[name] = t
            assistant_counts[name] = a
            total_counts[name] = t + a
        return teacher_counts, assistant_counts, total_counts

    def test_default_config_totals_are_balanced(self):
        """With the default config, total workload spread must be <= 1."""
        teachers = []
        constraints = ScheduleConstraints()
        for entry in Config.TEACHERS:
            teachers.append(Teacher(
                name=entry["name"],
                unavailable_dates=entry.get("unavailable_dates", []),
                allowed_roles=entry.get("roles", [TEACHER_ROLE, ASSISTANT_ROLE]),
            ))
            constraints.unavailable_dates[entry["name"]] = entry.get("unavailable_dates", [])
        for d, cfg in Config.SPECIAL_DATES.items():
            constraints.special_dates[d] = cfg

        dates = ScheduleGenerator.generate_schedule_dates(
            Config.DEFAULT_START_DATE, Config.DEFAULT_END_DATE
        )
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        _, _, totals = self._counts(schedule, [t.name for t in teachers])
        spread = max(totals.values()) - min(totals.values())
        self.assertLessEqual(spread, 1,
                             f"Разброс нагрузки {spread} > 1: {totals}")

        # Total assignments must equal 2 per date (teacher + assistant)
        self.assertEqual(sum(totals.values()), 2 * len(dates))

    def test_assistant_only_teacher_catches_up_in_total_load(self):
        """
        An assistant-only teacher (Илья-like) must receive enough assistant slots
        so his/her TOTAL workload matches the rest of the group.
        """
        entries = [
            {"name": "Саша"},
            {"name": "Андрей"},
            {"name": "Людмила"},
            {"name": "Даня"},
            {"name": "Натали"},
            {"name": "Илья", "roles": [ASSISTANT_ROLE]},
            {"name": "Карина"},
        ]
        teachers, constraints = self._build_teachers(entries)
        dates = ScheduleGenerator.generate_schedule_dates(date(2026, 9, 20), date(2026, 12, 27))
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        _, _, totals = self._counts(schedule, [t.name for t in teachers])
        spread = max(totals.values()) - min(totals.values())
        self.assertLessEqual(spread, 1, f"Разброс нагрузки {spread} > 1: {totals}")
        # Илья must never teach
        self.assertEqual(schedule.get_teacher_count("Илья", TEACHER_ROLE), 0)

    def test_role_constraints_respected(self):
        """Teachers may only be assigned roles they are allowed to take."""
        entries = [
            {"name": "УчительТок", "roles": [TEACHER_ROLE]},
            {"name": "ПомощникТок", "roles": [ASSISTANT_ROLE]},
        ]
        teachers, constraints = self._build_teachers(entries)
        dates = ScheduleGenerator.generate_schedule_dates(date(2026, 9, 20), date(2026, 10, 11))
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        self.assertEqual(schedule.get_teacher_count("ПомощникТок", TEACHER_ROLE), 0)
        self.assertEqual(schedule.get_teacher_count("УчительТок", ASSISTANT_ROLE), 0)
        # Both teachers must be used every Sunday (2 teachers per date)
        for d in dates:
            self.assertEqual(len(schedule.get_teachers_for_date(d)), 2, f"Дата {d} не укомплектована")

    def test_unavailable_teachers_not_assigned(self):
        """A teacher with an unavailable date must not be assigned on it."""
        unavail = date(2026, 10, 4)
        entries = [
            {"name": "Саша", "unavailable_dates": [unavail]},
            {"name": "Андрей"},
            {"name": "Людмила"},
        ]
        teachers, constraints = self._build_teachers(entries)
        dates = ScheduleGenerator.generate_schedule_dates(date(2026, 10, 4), date(2026, 10, 4))
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        self.assertEqual(schedule.get_role("Саша", unavail), "")

    def test_required_teacher_on_special_date(self):
        """The required teacher must be the 'учитель' on the special date."""
        special_date = date(2026, 9, 20)
        entries = [
            {"name": "Даня"},
            {"name": "Саша"},
            {"name": "Андрей"},
        ]
        teachers, constraints = self._build_teachers(entries)
        constraints.special_dates[special_date] = {"required_teacher": "Даня", "min_teachers": 2}
        dates = ScheduleGenerator.generate_schedule_dates(special_date, special_date)
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        self.assertEqual(schedule.get_role("Даня", special_date), TEACHER_ROLE)

    def test_required_teacher_from_real_config_on_20_sep(self):
        """
        Regression: with the real Config, the required teacher from SPECIAL_DATES
        (Даня on 20.09.2026) must be the 'учитель' on that date in the full schedule.
        """
        teachers = []
        constraints = ScheduleConstraints()
        for entry in Config.TEACHERS:
            teachers.append(Teacher(
                name=entry["name"],
                unavailable_dates=entry.get("unavailable_dates", []),
                allowed_roles=entry.get("roles", [TEACHER_ROLE, ASSISTANT_ROLE]),
            ))
            constraints.unavailable_dates[entry["name"]] = entry.get("unavailable_dates", [])
        for d, cfg in Config.SPECIAL_DATES.items():
            constraints.special_dates[d] = cfg

        dates = ScheduleGenerator.generate_schedule_dates(
            Config.DEFAULT_START_DATE, Config.DEFAULT_END_DATE
        )
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        special_date = date(2026, 9, 20)
        self.assertEqual(schedule.get_role("Даня", special_date), TEACHER_ROLE,
                         "Даня обязан быть учителем 20.09 по SPECIAL_DATES")
        self.assertNotEqual(schedule.get_role("Саша", special_date), TEACHER_ROLE,
                            "Саша не должен подменять обязательного учителя 20.09")

    def test_no_one_in_both_roles_same_date(self):
        """The same teacher cannot be both teacher and assistant on one date."""
        entries = [
            {"name": "Саша"},
            {"name": "Андрей"},
            {"name": "Людмила"},
        ]
        teachers, constraints = self._build_teachers(entries)
        dates = ScheduleGenerator.generate_schedule_dates(date(2026, 9, 20), date(2026, 10, 11))
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        for d in dates:
            assigned = schedule.get_teachers_for_date(d)
            self.assertEqual(len(assigned), len(set(assigned)), f"Дублирование на дате {d}")

    def test_spacing_no_consecutive_weeks_when_possible(self):
        """
        With enough teachers nobody should serve several weeks in a row:
        consecutive-date assignments should be avoided thanks to the
        last_assigned tie-breaker.
        """
        entries = [
            {"name": "Саша"},
            {"name": "Андрей"},
            {"name": "Людмила"},
            {"name": "Даня"},
            {"name": "Натали"},
            {"name": "Карина"},
        ]
        teachers, constraints = self._build_teachers(entries)
        dates = ScheduleGenerator.generate_schedule_dates(date(2026, 9, 20), date(2026, 10, 25))
        schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)

        consecutive = 0
        for name in [t.name for t in teachers]:
            for i in range(1, len(dates)):
                if (schedule.get_role(name, dates[i]) != ""
                        and schedule.get_role(name, dates[i - 1]) != ""):
                    consecutive += 1
        # 6 teachers x 6 Sundays with 2 roles each: perfect spacing gives 0 consecutive
        self.assertEqual(consecutive, 0, f"Есть {consecutive} дежурств подряд")


if __name__ == "__main__":
    unittest.main()