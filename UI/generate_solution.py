"""here we call the solver and generate the solution"""

import pandas as pd
import streamlit as st

from shifts_generator.utils.time import CalendarManager

if "doctors" not in st.session_state or len(st.session_state["doctors"]) == 0:
    st.warning("Please enter the team information first.")

doctors_df = pd.DataFrame(st.session_state["doctors"], columns=["Name", "Role"])
st.dataframe(doctors_df)

cal = CalendarManager(st.session_state.date_input.year, st.session_state.date_input.month)
# st.write(cal.dates)
