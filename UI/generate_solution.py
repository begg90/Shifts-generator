"""here we call the solver and generate the solution"""

import pandas as pd
import streamlit as st

from shifts_generator.utils.time import CalendarManager

if "doctors" not in st.session_state or len(st.session_state["doctors"]) == 0:
    st.warning("Please enter the team information first.")

if "doctors" in st.session_state and len(st.session_state["doctors"]) > 0:
    doctors_df = pd.DataFrame(st.session_state["doctors"], columns=["Name", "Role"])
    st.dataframe(doctors_df)

if "date_input" not in st.session_state:
    st.session_state.date_input = pd.to_datetime("today").date()

cal = CalendarManager(st.session_state.date_input.year, st.session_state.date_input.month)
st.write(cal.dates)
