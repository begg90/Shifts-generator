"""here we create all CP-SAT variables"""

from dataclasses import dataclass, field

from ortools.sat.python import cp_model
from pandas import MultiIndex, Series

# NAMING:
# possibilities for names of variables:
# we need one variable for shifts that last one day: e.g. daily_shift or single_day_shift
#         one variable for shifts that last more than one day: e.g. block_shift or multi_day_shift
# This decision influence the name of the relative index too: e.g. daily_index/block_index or
#                                                                  single_day_index/multi_day_index


@dataclass
class Variables:
    """A class that contains model variable types.

    At least one of attribute daily_index or block_index must be provided.

    Attributes:
        model: a cp-SAT model
        daily_index: sequence of tuples (name, date, shift_type) where date is each day of the month
        block_index: sequence of tuples (name, week, shift_type)
        daily_shift: cp-SAT boolean variable indexed with daily_index
        block_shift: cp-SAT boolean variable indexed with block_index
    """

    model: cp_model.CpModel
    daily_index: MultiIndex | None = None
    block_index: MultiIndex | None = None
    daily_shift: Series | None = field(init=False, default=None)
    block_shift: Series | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        """create shift variable conditional to given index type"""
        # TODO: whether the shift is daily or block depends on the choice of shift types.
        # There should eventually be a way to select the variable type depending on this.
        # daily_index and block_index contain the information already, for example.
        # For now, giving or not daily/block_index is what makes the choice of variable type.
        if self.daily_index is None and self.block_index is None:
            raise ValueError("At least one of daily_index or block_index must be provided.")
        if self.daily_index is not None:
            self.daily_shift = self.model.new_bool_var_series("daily_shift", self.daily_index)
        if self.block_index is not None:
            self.block_shift = self.model.new_bool_var_series("block_shift", self.block_index)
