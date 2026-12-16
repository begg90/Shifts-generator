from itertools import pairwise
from types import SimpleNamespace

import pytest
from pandas import Timestamp

from shifts_generator.domain.enums import Seniority, ShiftList
from shifts_generator.domain.models import DEFAULT_SHIFTS, Employee, Schedule, create_daily_index, create_weekly_index
from shifts_generator.utils.time import CalendarManager


@pytest.fixture
def schedule() -> Schedule:
    return Schedule(CalendarManager(2026, 9))


# ---------------------------
# Test dataclass Employee
# ---------------------------
def test_special_uses_available_shifts():
    shifts = (ShiftList.ON_CALL_NIGHT, ShiftList.ON_DUTY_WEEK)
    doc = Employee(name="John", seniority=Seniority.SPECIAL, available_shifts=shifts)
    assert doc.available_shifts == shifts


def test_special_without_available_shifts_raises():
    with pytest.raises(ValueError, match="SPECIAL"):
        Employee(name="John", seniority=Seniority.SPECIAL)


def test_special_with_empty_shifts_raises():
    with pytest.raises(ValueError):
        Employee(name="John", seniority=Seniority.SPECIAL, available_shifts=())


def test_available_shifts_rejected_for_not_special():
    shifts = (ShiftList.ON_CALL_NIGHT, ShiftList.ON_DUTY_WEEK)
    with pytest.raises(ValueError):
        Employee(name="John", seniority=Seniority.JUNIOR, available_shifts=shifts)


@pytest.mark.parametrize("seniority", DEFAULT_SHIFTS)
def test_default_shifts_match_seniority(seniority: Seniority):
    doc = Employee(name="John", seniority=seniority)
    assert doc.available_shifts == DEFAULT_SHIFTS[seniority]


# ---------------------------
# Test dataclass Schedule
# ---------------------------
@pytest.mark.parametrize("start", [Timestamp("2026-12-01"), Timestamp("2026-12-04")])
def test_select_alternate_days(start: Timestamp) -> None:
    cal = CalendarManager(2026, 12)
    obj = Schedule(cal, start)
    schedule = obj._select_alternate_days()
    values = list(schedule.values())

    assert schedule[start] == 1
    assert all(a + b == 1 for a, b in pairwise(values))


# ---------------------------
# Test functions
# ---------------------------
def test_daily_index_keeps_available_shifts_only():
    employee = [Employee("John", Seniority.SENIOR)]
    day = "2026-09-01"
    shifts = (ShiftList.ON_DUTY_WEEK, ShiftList.ON_CALL_NIGHT)
    schedule = SimpleNamespace(required={day: shifts})

    index = create_daily_index(employee, schedule)  # pyrefly: ignore[bad-argument-type] # using simpler structure in test

    expected = [("John", day, ShiftList.ON_CALL_NIGHT)]

    assert index.is_monotonic_increasing
    assert expected
    assert list(index) == expected


def test_weekly_index_keeps_valid_combos_only(schedule: Schedule):
    employees = [Employee("John", Seniority.JUNIOR), Employee("Jim", Seniority.SPECIAL, (ShiftList.ON_CALL_NIGHT,))]
    weekly_index = create_weekly_index(employees, schedule)

    assert weekly_index.is_monotonic_increasing
    assert "Jim" not in weekly_index.get_level_values("doctor")
    assert ShiftList.ON_DUTY_WEEK in weekly_index.get_level_values("shift_type")
    assert ShiftList.ON_CALL_NIGHT not in weekly_index.get_level_values("shift_type")
