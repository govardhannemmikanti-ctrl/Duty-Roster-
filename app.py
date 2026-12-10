
import streamlit as st
import pandas as pd
from datetime import date, timedelta

st.set_page_config(
    page_title="Duty Roster",
    page_icon="📋",
    layout="wide"
)

st.title("📋 NAMASTE SIR MOBILE CANTEEN")
st.subheader("Duty Roster Management System")

st.write("Daily Duty | Monthly Roster | Employee Management")

st.divider()

st.info("Welcome to Duty Roster")

today = date.today()

st.write("Today's Date:", today.strftime("%d/%m/%Y"))
st.write(
    "Tomorrow's Date:",
    (today + timedelta(days=1)).strftime("%d/%m/%Y")
)

st.success("Duty Roster application is running!")

st.caption("Admin and Manager login will be connected next.")

