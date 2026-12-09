import datetime

import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def at_new_shift() -> AppTest:
    at = AppTest.from_file("../UI/Home.py").run()
    at.session_state.logged_in = True
    at.run()
    return at.switch_page("../UI/new_shift.py").run()


def test_date_input(at_new_shift: AppTest):
    """The user can select the month and year he wants to work on."""
    at_new_shift.date_input[0].set_value(datetime.date(2030, 6, 1)).run()
    assert not at_new_shift.exception
    assert at_new_shift.session_state.date_input == datetime.date(2030, 6, 1)
    assert "The month selected is: June 2030" in at_new_shift.text[0].value
