import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def at_team_info() -> AppTest:
    at = AppTest.from_file("../UI/Home.py").run()
    at.session_state.logged_in = True
    at.run()
    return at.switch_page("../UI/team_info.py").run()


def test_adding_team_member(at_team_info: AppTest):
    """The user can add a new team member by entering their name and role, and clicking the "Add to the team" button."""
    at_team_info.text_input[0].set_value("Dr. Smith")
    at_team_info.selectbox[0].set_value("Senior")
    at_team_info.form_submit_button[0].click().run()
    assert not at_team_info.exception
    assert ["Dr. Smith", "Senior"] in at_team_info.session_state["doctors"]


@pytest.mark.parametrize(
    "name, role",
    [
        ("", "Senior"),
        ("John Doe", "-"),
        ("", "-"),
    ],
    ids=["no_name", "no_role", "both_missing"],
)
def test_adding_members_with_missing_fields(at_team_info: AppTest, name: str, role: str):
    """The user cannot add a new team member if either the name or the role is missing."""
    at_team_info.text_input("doctor_name").set_value(name)
    at_team_info.selectbox("doctor_role").set_value(role)
    at_team_info.form_submit_button[0].click().run()

    assert not at_team_info.exception
    assert len(at_team_info.warning) == 1
    assert at_team_info.warning[0].value == "Please complete correctly both fields for the team member."
    assert at_team_info.session_state["doctors"] == []
