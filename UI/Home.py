"""The home page for the app, our entrypoint.
It contains the login and logout functions, which are displayed depending on the value
of the logged_in key in the session state, and the other pages of the app, which are displayed
only when the user is logged in."""

import datetime

import streamlit as st

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


def login():
    """Display the login page. The users cannot see the other pages of the app until they log in."""
    st.title(":red[WELCOME TO OUR SHIFTS GENERATOR APP!]")
    st.write("Please log in to continue.")
    if st.button("Log in"):
        st.session_state.logged_in = True
        st.rerun()


def logout():
    """Allows the user to log out and clears the session state."""
    st.write("You are logged in. Click the button below to log out.")
    if st.button("Log out", key="logout_button"):
        st.session_state.logged_in = False
        st.session_state["doctors"] = []
        st.session_state["date_input"] = datetime.date.today()
        st.rerun()


login_page = st.Page(login, title="Log in", icon=":material/login:")
logout_page = st.Page(logout, title="Log out", icon=":material/logout:")
team_info = st.Page("team_info.py", title="Team information", icon=":material/group:")
new_shift_page = st.Page("new_shift.py", title="Create new shift", icon=":material/calendar_month:")
generate_solution_page = st.Page("generate_solution.py", title="Generate solution", icon=":material/rocket_launch:")

if st.session_state.logged_in:
    pg = st.navigation(
        {
            "Account": [logout_page],
            "Team": [team_info],
            "Shifts": [new_shift_page],
            "Solution": [generate_solution_page],
        }
    )
else:
    pg = st.navigation([login_page])

pg.run()
