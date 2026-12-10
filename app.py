
import streamlit as st
from datetime import date, timedelta
from supabase import create_client

st.set_page_config(
    page_title="Duty Roster",
    page_icon="📋",
    layout="wide"
)

st.title("📋 NAMASTE SIR MOBILE CANTEEN")
st.subheader("Duty Roster Management System")

st.write("Daily Duty | Monthly Roster | Employee Management")
st.divider()

try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

    # Test database API connection
    result = (
        supabase.table("locations")
        .select("id")
        .limit(1)
        .execute()
    )

    st.success("Supabase connection successful!")

except Exception as e:
    st.error("Connection error. Please check Supabase Secrets.")
    st.caption(str(e))

today = date.today()

st.write("Today's Date:", today.strftime("%d/%m/%Y"))
st.write(
    "Tomorrow's Date:",
    (today + timedelta(days=1)).strftime("%d/%m/%Y")
)
