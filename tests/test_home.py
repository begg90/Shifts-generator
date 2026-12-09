import datetime

import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["../UI/LoadData.py", "../UI/new_shift.py", "../UI/team_info.py", "../UI/Visualize.py"]
at = AppTest.from_file("../UI/Home.py").run()


@pytest.mark.parametrize("page", PAGES)
def test_login_page_block_view(page: str):
    """The user cannot see the other pages of the app until they log in."""
    at.session_state.logged_in = False
    with pytest.raises(ValueError):
        at.switch_page(page).run()


def test_login_page_view():
    """The user can see the login page when they are not logged in."""
    at.session_state.logged_in = False
    assert "WELCOME TO OUR SHIFTS GENERATOR APP!" in at.title[0].value
    assert not at.button[0].value


def test_login_button_click():
    """The user can log in by clicking the login button."""
    at.session_state.logged_in = False
    at.button[0].click().run()
    assert at.session_state.logged_in


def test_logout_reset_session_state():
    """The user can log out by clicking the logout button, which resets the session state."""
    at.session_state.logged_in = True
    at.session_state["doctors"] = ["Dr. Smith"]
    at.session_state["date_input"] = "2024-06-01"
    at.button[0].click().run()
    assert not at.session_state.logged_in
    assert at.session_state["doctors"] == []
    assert at.session_state["date_input"] == datetime.date.today()
