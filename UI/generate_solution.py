"""here we call the solver and generate the solution"""

import pandas as pd
import streamlit as st

if "doctors" not in st.session_state or len(st.session_state["doctors"]) == 0:
    st.warning("Please enter the team information first.")

doctors_df = pd.DataFrame(st.session_state["doctors"], columns=["Name", "Role"])
st.dataframe(doctors_df)
