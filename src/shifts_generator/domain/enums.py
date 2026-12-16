"""Symbolic constants grouped in classes."""

from enum import Enum, StrEnum


class Seniority(Enum):
    "Seniority levels represented by strings."

    JUNIOR = "junior"
    MEDIOR = "medior"
    SENIOR = "senior"
    SPECIAL = "special"


class ShiftList(StrEnum):
    "Shift types represented by strings."

    # TODO: complete list of shifts with appropriate naming
    # names in Italian, and tmp choices in English:
    # guardia diurna            ON_DUTY_WEEK
    # aiuto guardia diurna      ON_DUTY_WEEK_SUPPORT
    # reperibile giorno/notte   ON_CALL_NIGHT/ON_CALL_24h
    # AROS giorno/notte         ER_SUPPORT_DAY/ER_SUPPORT_NIGHT
    # TODO: NB. on_call_night/on_call_24h does not matter for the solver.
    # They might as well become one shift type, ON_CALL. Check with users
    ON_DUTY_WEEK = "on_duty_week"
    ON_DUTY_WEEK_SUPPORT = "on_duty_week_support"
    ON_CALL_NIGHT = "on_call_night"
    ON_CALL_24h = "on_call_24h"
    ER_SUPPORT_DAY = "er_support_day"
    ER_SUPPORT_NIGHT = "er_support_night"
