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

            
            st.subheader("📋 Daily Duty Roster")

            selected_date = st.date_input(
                "Select Roster Date",
                value=today,
                key="roster_date"
            )

            try:
                # Employee master
                emp_result = (
                    supabase.table("employees")
                    .select("id,employee_name,employee_type")
                    .eq("active", True)
                    .execute()
                )

                employees = {
                    str(e["id"]): e
                    for e in emp_result.data
                }

                # Location master
                loc_result = (
                    supabase.table("locations")
                    .select("id,name")
                    .eq("active", True)
                    .execute()
                )

                locations = {
                    str(loc["id"]): loc["name"]
                    for loc in loc_result.data
                }

                # Duty entries for selected date
                duty_result = (
                    supabase.table("duty_roster")
                    .select(
                        "id,duty_date,employee_id,location_id,shift"
                    )
                    .eq("duty_date", selected_date.isoformat())
                    .execute()
                )

                # Additional locations for each duty
                child_result = (
                    supabase.table("duty_roster_locations")
                    .select("duty_roster_id,location_id")
                    .execute()
                )

                child_locations = {}
                for item in child_result.data:
                    duty_id = str(item["duty_roster_id"])
                    child_locations.setdefault(duty_id, []).append(
                        str(item["location_id"])
                    )

                # Weekly OFF
                off_result = (
                    supabase.table("weekly_off")
                    .select("employee_id,weekday")
                    .execute()
                )

                # Leave records
                leave_result = (
                    supabase.table("leaves")
                    .select("employee_id,from_date,to_date")
                    .execute()
                )

                leave_ids = set()
                for leave in leave_result.data:
                    if (
                        leave["from_date"] <= selected_date.isoformat()
                        <= leave["to_date"]
                    ):
                        leave_ids.add(str(leave["employee_id"]))

                duty_employee_ids = set()
                roster_rows = []

                for duty in duty_result.data:
                    emp_id = str(duty["employee_id"])

                    if emp_id not in employees:
                        continue

                    if emp_id in leave_ids:
                        continue

                    employee = employees[emp_id]
                    duty_employee_ids.add(emp_id)

                    location_ids = child_locations.get(
                        str(duty["id"]), []
                    )

                    if not location_ids:
                        location_ids = [str(duty["location_id"])]

                    location_names = [
                        locations[lid]
                        for lid in location_ids
                        if lid in locations
                    ]

                    roster_rows.append({
                        "priority": (
                            0 if employee["employee_type"] == "regular"
                            else 1
                        ),
                        "S.NO": 0,
                        "NAMES": employee["employee_name"],
                        "LOCATION": " and ".join(location_names),
                        "SHIFT": duty["shift"]
                    })

                # Weekly OFF entries
                off_ids = set()

                for item in off_result.data:
                    emp_id = str(item["employee_id"])

                    if (
                        emp_id in employees
                        and item["weekday"] == selected_date.weekday()
                        and emp_id not in duty_employee_ids
                        and emp_id not in leave_ids
                    ):
                        off_ids.add(emp_id)

                for emp_id in off_ids:
                    employee = employees[emp_id]
                    roster_rows.append({
                        "priority": 2,
                        "S.NO": 0,
                        "NAMES": employee["employee_name"],
                        "LOCATION": "",
                        "SHIFT": "W/OFF"
                    })

                # Leave entries
                for emp_id in leave_ids:
                    if emp_id not in employees:
                        continue

                    employee = employees[emp_id]
                    roster_rows.append({
                        "priority": 3,
                        "S.NO": 0,
                        "NAMES": employee["employee_name"],
                        "LOCATION": "",
                        "SHIFT": "LEAVE"
                    })

                # Final sorting
                roster_rows.sort(
                    key=lambda x: (
                        x["priority"],
                        x["NAMES"].lower()
                    )
                )

                for number, item in enumerate(roster_rows, start=1):
                    item["S.NO"] = number

                display_rows = [
                    {
                        "S.NO": item["S.NO"],
                        "NAMES": item["NAMES"],
                        "LOCATION": item["LOCATION"],
                        "SHIFT": item["SHIFT"]
                    }
                    for item in roster_rows
                ]

                st.markdown(
                    f"**NAMASTE SIR MOBILE CANTEEN DUTY ROTA ON "
                    f"{selected_date.strftime('%d/%m/%Y')}**"
                )

                if display_rows:
                    st.dataframe(
                        display_rows,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info(
                        "No duty, W/OFF or LEAVE entries for this date."
                    )

            except Exception:
                st.error(
                    "Could not load the roster. Please check "
                    "the Supabase tables and permissions."
                )

            
            st.divider()
            st.subheader("➕ Add New Duty")

            employee_options = {
                f'{e["employee_name"]} (ID: {e["id"]})': e["id"]
                for e in emp_result.data
            }

            location_options = {
                loc["name"]: loc["id"]
                for loc in loc_result.data
            }

            shift_options = [
                "A", "D", "G", "Bk", "Bk2", "B", "C", "6:00pm"
            ]

            if employee_options and location_options:

                with st.form("add_duty_form"):

                    duty_date = st.date_input(
                        "Duty Date",
                        value=tomorrow,
                        key="add_duty_date"
                    )

                    employee_name = st.selectbox(
                        "Select Employee",
                        list(employee_options.keys())
                    )

                    first_location = st.selectbox(
                        "First Location",
                        list(location_options.keys())
                    )

                    second_options = [
                        "None"
                    ] + [
                        name for name in location_options
                        if name != first_location
                    ]

                    second_location = st.selectbox(
                        "Second Location (Optional)",
                        second_options
                    )

                    shift = st.selectbox(
                        "Select Shift",
                        shift_options
                    )

                    save_duty = st.form_submit_button(
                        "Save Duty",
                        use_container_width=True
                    )

                if save_duty:

                    employee_id = employee_options[employee_name]
                    first_id = location_options[first_location]

                    selected_location_ids = [first_id]

                    if second_location != "None":
                        selected_location_ids.append(
                            location_options[second_location]
                        )

                    try:
                        # Prevent duplicate employee entry
                        existing = (
                            supabase.table("duty_roster")
                            .select("id")
                            .eq("duty_date", duty_date.isoformat())
                            .eq("employee_id", employee_id)
                            .execute()
                        )

                        if existing.data:
                            st.error(
                                "This employee already has a duty "
                                "entry for this date."
                            )

                        else:
                            # Save main duty row
                            saved = (
                                supabase.table("duty_roster")
                                .insert({
                                    "duty_date": duty_date.isoformat(),
                                    "employee_id": employee_id,
                                    "location_id": first_id,
                                    "shift": shift
                                })
                                .execute()
                            )

                            if not saved.data:
                                st.error("Duty was not saved.")

                            else:
                                duty_id = saved.data[0]["id"]

                                # Save all assigned locations
                                child_rows = [
                                    {
                                        "duty_roster_id": duty_id,
                                        "location_id": loc_id
                                    }
                                    for loc_id in selected_location_ids
                                ]

                                try:
                                    supabase.table(
                                        "duty_roster_locations"
                                    ).insert(child_rows).execute()

                                    st.success(
                                        "Duty saved successfully!"
                                    )
                                    st.rerun()

                                except Exception:
                                    # Remove incomplete duty
                                    supabase.table(
                                        "duty_roster"
                                    ).delete().eq(
                                        "id", duty_id
                                    ).execute()

                                    st.error(
                                        "Could not save locations. "
                                        "The incomplete duty was removed."
                                    )

                    except Exception:
                        st.error(
                            "Could not save duty. Check database "
                            "permissions and try again."
                        )

            else:
                st.warning(
                    "Please add active employees and locations first."
                    )

            
            st.divider()
            st.subheader("👥 Employee Master")

            with st.expander("➕ Add New Employee"):

                with st.form("add_employee_form"):
                    new_employee_name = st.text_input(
                        "Employee Name"
                    )

                    new_employee_type = st.selectbox(
                        "Employee Type",
                        ["regular", "odc"]
                    )

                    add_employee = st.form_submit_button(
                        "Add Employee"
                    )

                if add_employee:
                    if not new_employee_name.strip():
                        st.error("Enter employee name.")
                    else:
                        try:
                            existing_names = [
                                e["employee_name"].strip().lower()
                                for e in emp_result.data
                            ]

                            if new_employee_name.strip().lower() in existing_names:
                                st.error("Employee already exists.")
                            else:
                                supabase.table("employees").insert({
                                    "employee_name": new_employee_name.strip(),
                                    "employee_type": new_employee_type,
                                    "active": True
                                }).execute()

                                st.success("Employee added successfully!")
                                st.rerun()

                        except Exception:
                            st.error("Could not add employee.")

            with st.expander("➖ Deactivate Employee"):

                active_employees = [
                    e for e in emp_result.data
                    if e["employee_name"]
                ]

                employee_to_deactivate = st.selectbox(
                    "Select Employee",
                    active_employees,
                    format_func=lambda e: e["employee_name"],
                    key="deactivate_employee"
                )

                confirm_deactivate = st.checkbox(
                    "Confirm deactivation"
                )

                if st.button("Deactivate Employee"):
                    if not confirm_deactivate:
                        st.warning("Please confirm first.")
                    else:
                        try:
                            supabase.table("employees").update({
                                "active": False
                            }).eq(
                                "id",
                                employee_to_deactivate["id"]
                            ).execute()

                            st.success(
                                "Employee deactivated. "
                                "Historical records are preserved."
                            )
                            st.rerun()

                        except Exception:
                            st.error("Could not deactivate employee.")
                            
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
        
