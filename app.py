import streamlit as st
from supabase import create_client
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="Duty Roster",
    page_icon="📋",
    layout="wide"
)

st.title("📋 NAMASTE SIR MOBILE CANTEEN")
st.subheader("Duty Roster Management System")

def clear_login():
    for key in [
        "logged_in", "access_token", "refresh_token",
        "user_id", "user_role", "user_name"
    ]:
        st.session_state.pop(key, None)

def get_database():
    client = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
    client.auth.set_session(
        st.session_state.access_token,
        st.session_state.refresh_token
    )
    session = client.auth.get_session()

    if session:
        st.session_state.access_token = session.access_token
        st.session_state.refresh_token = session.refresh_token

    return client

# LOGIN SCREEN
if not st.session_state.get("logged_in", False):

    st.header("Login")

    with st.form("login_form"):
        mobile = st.text_input("Mobile Number")
        password = st.text_input(
            "Password",
            type="password"
        )
        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if submitted:
        if not mobile.strip() or not password:
            st.error("Enter mobile number and password.")
        else:
            try:
                url = st.secrets["SUPABASE_URL"]
                key = st.secrets["SUPABASE_KEY"]
                secret = st.secrets["SUPABASE_SECRET_KEY"]

                # Server-side mobile lookup
                admin_client = create_client(url, secret)

                result = (
                    admin_client.table("profiles")
                    .select(
                        "id,email,role,active,full_name,mobile"
                    )
                    .eq("mobile", mobile.strip())
                    .limit(1)
                    .execute()
                )

                if not result.data:
                    st.error("Invalid mobile number or password.")
                else:
                    profile = result.data[0]

                    if not profile["active"]:
                        st.error("This account is inactive.")
                    elif not profile.get("email"):
                        st.error("Login setup is incomplete.")
                    else:
                        auth_client = create_client(url, key)

                        auth_result = (
                            auth_client.auth.sign_in_with_password({
                                "email": profile["email"],
                                "password": password
                            })
                        )

                        session = auth_result.session

                        if (
                            not session
                            or auth_result.user.id != profile["id"]
                        ):
                            st.error("Login failed.")
                        else:
                            st.session_state.logged_in = True
                            st.session_state.access_token = (
                                session.access_token
                            )
                            st.session_state.refresh_token = (
                                session.refresh_token
                            )
                            st.session_state.user_id = profile["id"]
                            st.session_state.user_role = profile["role"]
                            st.session_state.user_name = (
                                profile.get("full_name") or "User"
                            )
                            st.rerun()

            except Exception:
                st.error(
                    "Login failed. Check your account setup."
                )

# DASHBOARD
else:
    try:
        supabase = get_database()

        col1, col2 = st.columns([3, 1])

        with col1:
            st.header(
                f"Welcome, {st.session_state.user_name}"
            )
            st.write(
                "Role:",
                st.session_state.user_role.upper()
            )

        with col2:
            if st.button("Logout"):
                clear_login()
                st.rerun()

        today = datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date()

        tomorrow = today + timedelta(days=1)

        st.divider()

        st.subheader("Dashboard Overview")

        st.write(
            "Today:",
            today.strftime("%d/%m/%Y")
        )
        st.write(
            "Tomorrow:",
            tomorrow.strftime("%d/%m/%Y")
        )

        if st.session_state.user_role == "admin":

            employees = (
                supabase.table("employees")
                .select("id")
                .eq("active", True)
                .execute()
            )

            locations = (
                supabase.table("locations")
                .select("id")
                .eq("active", True)
                .execute()
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Active Employees",
                len(employees.data)
            )

            c2.metric(
                "Active Locations",
                len(locations.data)
            )

            st.success("Admin Dashboard is connected.")

            st.subheader("Management Modules")
            st.write("""
            - Daily Duty Roster
            - Add, Edit and Delete Duty
            - Monthly Roster
            - Employee Master
            - Location Master
            - Weekly OFF
            - Leave Management
            - Manager Account Creation
            """)

        else:
            st.success("Manager login successful.")
            st.info(
                "Manager dashboard will be configured "
                "for the assigned outlet."
            )

    except Exception:
        clear_login()
        st.error(
            "Your login session needs refreshing. "
            "Please log in again."
        )

st.divider()
st.caption("Duty Roster Management System")
        
