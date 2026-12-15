"""Here we load json and csv and assemble input"""

from datetime import date, datetime
from pathlib import Path
from typing import Any, Self

import holidays
from pydantic import BaseModel, Field, field_validator, model_validator

from shifts_generator.domain.enums import Seniority, ShiftList
from shifts_generator.domain.models import Employee, Schedule
from shifts_generator.utils.time import CalendarManager

# TODO: architecture choice. json_loader.py and csv_loader.py can be deleted


# this is for CalendarManager (which could be renamed TimePlace, it sounds more appropriate)
class TimePlaceInput(BaseModel):
    """to do"""

    year: int = Field(default=datetime.now().year, frozen=True)
    month: int = Field(default=datetime.now().month, ge=1, le=12, frozen=True)
    country: str | None = Field(default="IT", frozen=True)
    region: str | None = Field(default="VR", frozen=True)

    @field_validator("year")
    @classmethod
    def _check_year_in_range(cls, year: int) -> int:
        # ruff: noqa: PLR2004
        if len(str(year)) == 2 or len(str(year)) == 4:
            return year
        raise ValueError("Year must be 2 or 4 digits.")

    @model_validator(mode="before")
    @classmethod
    def _reset_region(cls, data: object) -> object:
        if isinstance(data, dict) and "country" in data and "region" not in data:
            data = {**data, "region": None}
        return data

    @model_validator(mode="after")
    def _check_country_region(self) -> Self:
        if self.country not in holidays.list_supported_countries():
            raise ValueError(
                "Country must be a ISO 3166-1 alpha-2 code string supported by the python library holidays."
            )
        if self.region is not None and self.region not in holidays.country_holidays(self.country).subdivisions:
            raise ValueError(
                "Region must be a ISO 3166-1 alpha-2 code string "
                f"supported for country {self.country} by the python library holidays."
            )
        return self


class EmployeeInput(BaseModel):
    """to do"""

    name: str = Field(min_length=1, frozen=True)
    seniority: Seniority = Field(frozen=True)
    compatible_shifts: tuple[ShiftList] | None = Field(frozen=True)
    requested_leave: list[date] | None = Field(frozen=True)

    @model_validator(mode="after")
    def _check_compatible_shifts(self) -> Self:
        if self.seniority != Seniority.SPECIAL and self.compatible_shifts:
            raise ValueError(
                f"Employee {self.name}: custom shifts are only available for seniority {Seniority.SPECIAL.value}."
            )
        return self


class InputData(BaseModel):
    """to do"""

    time_and_place: TimePlaceInput
    employees: list[EmployeeInput]

    @model_validator(mode="after")
    def _check_requested_leave_in_range(self) -> Self:
        for employee in self.employees:
            if employee.requested_leave:
                for day in employee.requested_leave:
                    if day.month != self.time_and_place.month:
                        raise ValueError(
                            f"Requested leave must fall within selected month {self.time_and_place.month},\n"
                            f"date {day} does not."
                        )
        return self

    @model_validator(mode="after")
    def _non_identical_employees_names(self) -> Self:
        names = [employee.name.lower().strip() for employee in self.employees]
        duplicates = [i for i in set(names) if names.count(i) > 1]
        if duplicates:
            raise ValueError(f"Employees cannot have the same name.Duplicates: {duplicates}")
        return self


# TODO: load_csv() -> InputData.
# We'll see if it is needed. singledispatch from functools could be a solution, in case.


def load_input_from_file(file_name: str | Path) -> InputData:
    """load input from JSON file and validate its data"""

    return InputData.model_validate_json(Path(file_name).read_text())


def load_input_from_dict(d: dict[str, Any]) -> InputData:
    """Validate an already-parsed dictionary"""
    return InputData.model_validate(d)


def load_input(source: str | Path | dict[str, Any]) -> tuple[CalendarManager, Schedule, list[Employee]]:
    """Load and validate input, return it in objects CalendarManager, Schedule and a list of Employee."""
    if isinstance(source, dict):
        data = load_input_from_dict(source)
    elif isinstance(source, (str, Path)):
        data = load_input_from_file(source)
    else:
        raise TypeError(f"source must be a dict, str or Path, not {type(source).__name__}")

    cal = CalendarManager(
        data.time_and_place.year,
        data.time_and_place.month,
        # data.time_and_place.country, # TODO: later on
        # data.time_and_place.region
    )

    schedule = Schedule(cal)
    employees = []
    for employee in data.employees:
        employees.append(
            Employee(
                employee.name,
                employee.seniority,
                employee.compatible_shifts if employee.compatible_shifts is not None else (),
                # employee.requested_leave # TODO: later on
            )
        )

    return (cal, schedule, employees)
