"""On this page the user will be able to select the month and year he wants to work on, and the app will display the
corresponding calendar."""

import datetime

import streamlit as st

if "date_input" not in st.session_state:
    st.session_state["date_input"] = datetime.date.today()

st.date_input(
    "Select the month and year you want to work on",
    value=st.session_state["date_input"],
    min_value=datetime.date.today(),
    key="date_input",
    help="You need to select a day too for this to work, at least until the streamlit upgrade",
    persist_state="session",
)

st.text(f"The month selected is: {st.session_state.date_input.strftime('%B %Y')}")
