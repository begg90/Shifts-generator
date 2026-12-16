from typing import Any

import pytest
from freezegun import freeze_time
from pydantic import ValidationError

from shifts_generator.io.loader import EmployeeInput, InputData, TimePlaceInput, load_input

# Notes:
# Add these to a test and run pytest with -s to see the content of error_info
# print(error_info.value             )# the ValidationError instance
# print(error_info.type              )# the class: ValidationError
# print(str(error_info.value)        )# human-readable multi-line message
# print(error_info.value.errors()    )# list of dicts, one per error # This is the more useful
# print(error_info.value.error_count())  # number of errors
# print(error_info.value.json()      )# the same errors as a JSON string

# TimePlaceInput


@freeze_time("2026-09-01")
def test_timeplaceinput_defaults():
    model = TimePlaceInput()

    assert model.year == 2026  # noqa: PLR2004 # 2026 can be a magic number
    assert model.month == 9  # noqa: PLR2004 # 9 can be a magic number
    assert model.country == "IT"
    assert model.region == "VR"


@pytest.mark.parametrize("m", [1, 12])
def test_month_accepts_boundary_values(m: int):
    model = TimePlaceInput(month=m)
    assert model.month == m


@pytest.mark.parametrize(("m", "error_type"), [(0, "greater_than_equal"), (13, "less_than_equal")])
def test_month_rejects_invalid_values(m: int, error_type: str):
    with pytest.raises(ValidationError) as error_info:
        TimePlaceInput(month=m)

    errors = error_info.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == ("month",)
    assert errors[0]["type"] == error_type


def test_fields_are_frozen():
    model = TimePlaceInput()

    with pytest.raises(ValidationError) as error_info:
        model.month = 2  # pyrefly: ignore[read-only] # wrong by design

    assert error_info.value.errors()[0]["type"] == "frozen_field"


def test_year_digits_raises():
    with pytest.raises(ValidationError) as error_info:
        TimePlaceInput(year=1)

    assert error_info.value.errors()[0]["type"] == "value_error"


def test_only_country_leaves_region_empty():
    model = TimePlaceInput(country="US")
    assert model.region is None


def test_only_region_uses_default_country():
    m = TimePlaceInput(region="MI")
    assert (m.country, m.region) == ("IT", "MI")


@pytest.mark.parametrize(
    ("data", "field"),
    [
        ({"country": "XX"}, "country"),  # invalid country
        ({"region": "XX"}, "region"),  # invalid region
        ({"country": "DE", "region": "VR"}, "region"),  # valid region, wrong country
    ],
)
def test_unsupported_country_region_raises(data: dict[str, str], field: str):
    with pytest.raises(ValidationError) as error_info:
        TimePlaceInput.model_validate(data)

    errors = error_info.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == (field,)


# EmployeeInput
def test_employeeinput_defaults():
    employee = {
        "name": "John",
        "seniority": "junior",
    }
    assert EmployeeInput.model_validate(employee).requested_leave == ()
    assert EmployeeInput.model_validate(employee).compatible_shifts == ()


def test_empty_name_raises():
    employee = {
        "name": "",
        "seniority": "special",
        "compatible_shifts": [
            "on_duty_week",
        ],
        "requested_leave": ["2026-12-05", "2026-12-06"],
    }
    with pytest.raises(ValidationError) as error_info:
        EmployeeInput.model_validate(employee)

    errors = error_info.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == ("name",)


def test_non_special_compatible_shifts_raises():
    employee = {
        "name": "John",
        "seniority": "junior",
        "compatible_shifts": [
            "on_duty_week",
        ],
        "requested_leave": ["2026-12-05", "2026-12-06"],
    }
    with pytest.raises(ValidationError) as error_info:
        EmployeeInput.model_validate(employee)

    errors = error_info.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == ("compatible_shifts",)


# InputData


def test_requested_leave_in_month():
    employee = {"name": "John", "seniority": "junior", "requested_leave": ["2026-12-05", "2026-12-06"]}
    dateplace = {"year": 2026, "month": 9}
    input_dict = {"time_and_place": dateplace} | {"employees": [employee]}

    with pytest.raises(ValidationError):
        InputData.model_validate(input_dict)


def test_no_homonyms():
    employee1 = {"name": "John", "seniority": "junior", "requested_leave": ["2026-12-05", "2026-12-06"]}
    employee2 = {"name": "John", "seniority": "senior"}
    dateplace = {"year": 2026, "month": 9}
    input_dict = {"time_and_place": dateplace} | {"employees": [employee1, employee2]}

    with pytest.raises(ValidationError):
        InputData.model_validate(input_dict)


# load_input()
@pytest.mark.parametrize("bad_source", [None, 42, 3.5, ["a"], ("a",), b"data.json"])
def test_load_input_rejects_unsupported_types(bad_source: Any):
    with pytest.raises(TypeError, match="source must be a dict, str or Path"):
        load_input(bad_source)
