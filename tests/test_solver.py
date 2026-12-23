import pandas as pd
import pytest
from ortools.sat.python import cp_model

from shifts_generator.solver.variables import Variables


@pytest.fixture
def model() -> cp_model.CpModel:
    return cp_model.CpModel()


@pytest.fixture
def daily_index() -> pd.MultiIndex:
    return pd.MultiIndex.from_tuples(
        [
            ("John", pd.Timestamp("2026-09-01"), "on_call_night"),
            ("John", pd.Timestamp("2026-09-02"), "on_call_24h"),
            ("Jim", pd.Timestamp("2026-09-01"), "on_call_night"),
        ],
        names=["name", "date", "shift_type"],
    )


@pytest.fixture
def block_index() -> pd.MultiIndex:
    week = pd.Interval(pd.Timestamp("2026-09-07"), pd.Timestamp("2026-09-12"), closed="both")
    return pd.MultiIndex.from_tuples(
        [("John", week, "on_duty_week"), ("Jim", week, "on_duty_week")],
        names=["name", "week", "shift_type"],
    )


# ---------------------------
# Test dataclass Variables
# ---------------------------
def test_no_index_raises(model: cp_model.CpModel):
    with pytest.raises(ValueError, match="At least one"):
        Variables(model)


def test_daily_only(model: cp_model.CpModel, daily_index: pd.MultiIndex):
    v = Variables(model, daily_index=daily_index)
    assert v.block_shift is None
    assert v.daily_shift is not None
    assert v.daily_shift.index.equals(daily_index)
    assert len(model.proto.variables) == len(daily_index)


def test_block_only(model: cp_model.CpModel, block_index: pd.MultiIndex):
    v = Variables(model, block_index=block_index)
    assert v.daily_shift is None
    assert v.block_shift is not None
    assert v.block_shift.index.equals(block_index)
    assert len(model.proto.variables) == len(block_index)


def test_both(model: cp_model.CpModel, daily_index: pd.MultiIndex, block_index: pd.MultiIndex):
    v = Variables(model, daily_index, block_index)
    assert v.daily_shift is not None
    assert v.block_shift is not None
    assert len(model.proto.variables) == len(daily_index) + len(block_index)
