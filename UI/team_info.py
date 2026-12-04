"""This page allows the user to enter the information of the team members,
and displays the current list in a table."""

import pandas as pd
import streamlit as st

st.text("Enter the information of a team member, and the app will display the current list in a table.")

if "doctors" not in st.session_state:
    st.session_state["doctors"] = []


def store_team_member():
    """Store the team member's name and role in the doctors list."""
    name = st.session_state["doctor_name"]
    role = st.session_state["doctor_role"]
    if role == "-" or name.strip() == "":
        st.warning("Please complete correctly both fields for the team member.")
        return
    st.session_state["doctors"].append([name, role])
    st.success(f"{role} {name} added successfully!")


def add_team_member():
    """Add a new team member."""
    with st.form("team_info_form", width="content", clear_on_submit=True):
        st.write("Please enter the name and the role of the team members:")
        st.text_input("Name", key="doctor_name")
        st.selectbox("Role", options=["-", "Senior", "Medior", "Junior", "Special"], key="doctor_role")
        st.form_submit_button("Add to the team", on_click=store_team_member)


add_team_member()

st.text("Current team members:")
doctors_df = pd.DataFrame(st.session_state["doctors"], columns=["Name", "Role"])
st.dataframe(doctors_df)
