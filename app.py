
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Duty Roster Login",
    page_icon="📋",
    layout="centered"
)

st.title("📋 NAMASTE SIR MOBILE CANTEEN")
st.subheader("Duty Roster Management System")

# Keep login information in the server-side session
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if st.session_state.logged_in:
    st.success(
        f"Welcome, {st.session_state.user_name}!"
    )
    st.write("Role:", st.session_state.user_role)

    if st.button("Logout"):
        for key in [
            "logged_in", "user_name",
            "user_role", "user_id"
        ]:
            st.session_state.pop(key, None)
        st.rerun()

else:
    st.write("### Login")

    with st.form("login_form"):
        mobile = st.text_input(
            "Mobile Number",
            placeholder="Enter your registered mobile number"
        )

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
                publishable_key = st.secrets["SUPABASE_KEY"]
                secret_key = st.secrets["SUPABASE_SECRET_KEY"]

                # Server-side lookup using secret key
                admin_client = create_client(
                    url, secret_key
                )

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
                        st.error(
                            "Login setup is incomplete. Contact Admin."
                        )

                    else:
                        # Authenticate with publishable key
                        auth_client = create_client(
                            url, publishable_key
                        )

                        auth_result = (
                            auth_client.auth.sign_in_with_password({
                                "email": profile["email"],
                                "password": password
                            })
                        )

                        if (
                            not auth_result.user
                            or auth_result.user.id != profile["id"]
                        ):
                            st.error(
                                "Invalid mobile number or password."
                            )

                        else:
                            st.session_state.logged_in = True
                            st.session_state.user_id = profile["id"]
                            st.session_state.user_role = profile["role"]
                            st.session_state.user_name = (
                                profile.get("full_name") or "User"
                            )

                            st.rerun()

            except Exception:
                st.error(
                    "Login failed. Check account setup or contact Admin."
                )

st.divider()
st.caption("Secure login | Admin and Manager access")
                
