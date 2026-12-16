"""This module handles loading and validation of input.

It contains the BaseModel classes:
TimePlaceInput
EmployeeInput
InputData

It is possible to load from JSON or from dictionary with
the functions load_input_from_file and load_input_from_dict
respectively.

The function load_input() returns the input assembled into
objects that can be given as input to the solver.

Usage example:

employee_dict = {
"name": "John",
"seniority": "special",
"compatible_shifts": ["on_duty_week"],
"requested_leave": ["2026-12-05", "2026-12-06"],
}
dateplace_dict = {"year": 2026, "month": 12, "country": "IT", "region": "VR"}
input_dict = {"time_and_place": dateplace_dict} | {"employees": [employee_dict]}

load_input(input_dict)


"""

from datetime import date, datetime
from pathlib import Path
from typing import Any, Self

import holidays
from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator, model_validator

from shifts_generator.domain.enums import Seniority, ShiftList
from shifts_generator.domain.models import Employee, Schedule
from shifts_generator.utils.time import CalendarManager

# TODO: architecture choice. json_loader.py and csv_loader.py can be deleted


# TODO: this is for CalendarManager (which could be renamed TimePlace, it sounds more appropriate)
class TimePlaceInput(BaseModel):
    """A class to validate time and place input.

    Atributes:
        year: integer representing the year, e.g. 2026
            Default is current year.
        month: integer representing the month, e.g. 9
            Default is current month.
        country: ISO 3166-1 alpha-2 code of the country.
            Default is set to "IT" (Italy)
        region: ISO 3166-1 alpha-2 code of the region.
            Default is set to "VR" (Verona)
    """

    model_config = ConfigDict(extra="forbid")

    year: int = Field(default_factory=lambda: datetime.now().year, frozen=True)
    month: int = Field(default_factory=lambda: datetime.now().month, ge=1, le=12, frozen=True)
    country: str = Field(default="IT", frozen=True)
    region: str | None = Field(default="VR", frozen=True)

    @model_validator(mode="before")
    @classmethod
    def _region_empty_if_only_country(cls, data: object) -> object:
        # country given without region: region stays empty, not set to default
        if isinstance(data, dict) and "country" in data and "region" not in data:
            data = {**data, "region": None}
        return data

    @field_validator("year")
    @classmethod
    def _check_year_in_range(cls, year: int) -> int:
        # ruff: noqa: PLR2004 # 2 and 4 can be magic numbers
        if len(str(year)) == 2 or len(str(year)) == 4:
            return year
        raise ValueError("Year must be 2 or 4 digits.")

    @field_validator("country")
    @classmethod
    def _check_country(cls, country: str) -> str:
        if country not in holidays.list_supported_countries():
            raise ValueError(
                "Country must be a ISO 3166-1 alpha-2 code string supported by the python library holidays."
            )
        return country

    @field_validator("region")
    @classmethod
    def _check_region(cls, region: str | None, info: ValidationInfo) -> str | None:
        country = info.data.get("country")
        if region is None or country is None:
            # nothing to check or country already failed
            return region
        if region not in holidays.country_holidays(country).subdivisions:
            raise ValueError(
                "Region must be a ISO 3166-1 alpha-2 code string "
                f"supported for country {country} by the python library holidays."
            )
        return region


class EmployeeInput(BaseModel):
    """A class to validate employee data input.

    Attributes:
        name: name of the Employee
        seniority: seniority level of the Employee
        compatible_shifts: shifts that can be assigned to the Employee
            Default tuple().
        requested_leave: days of requested leave
            Default tuple().
    """

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, frozen=True)
    seniority: Seniority = Field(frozen=True)
    compatible_shifts: tuple[ShiftList, ...] = Field(default=(), frozen=True)
    requested_leave: tuple[date, ...] = Field(default=(), frozen=True)

    @field_validator("compatible_shifts")
    @classmethod
    def _check_compatible_shifts(
        cls, compatible_shifts: tuple[ShiftList, ...], info: ValidationInfo
    ) -> tuple[ShiftList, ...]:
        seniority = info.data.get("seniority")
        if seniority != Seniority.SPECIAL and compatible_shifts:
            raise ValueError(f"Custom shifts are only available for seniority {Seniority.SPECIAL.value}.")
        return compatible_shifts


class InputData(BaseModel):
    """A class that assembles TimePlaceInput and EmployeeInput

    Attributes:
    time_and_place: a TimePlaceInput instance
    employees: a list of EmployeeInput instances
    """

    model_config = ConfigDict(extra="forbid")

    time_and_place: TimePlaceInput
    employees: list[EmployeeInput]

    @model_validator(mode="after")
    def _check_requested_leave_in_range(self) -> Self:
        for employee in self.employees:
            if employee.requested_leave:
                for day in employee.requested_leave:
                    if day.month != self.time_and_place.month:
                        raise ValueError(
                            f"Employee {employee.name}: "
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
# We'll see if it is needed. singledispatch from functools could be handy, in case.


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
                employee.compatible_shifts,
                # employee.requested_leave # TODO: later on
            )
        )

    return (cal, schedule, employees)


print(load_input("data/test_data/small.json"))
