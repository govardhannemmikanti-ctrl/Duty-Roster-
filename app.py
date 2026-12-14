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
        login_id = st.text_input(
    "Admin Gmail / Manager Mobile Number"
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
        if not login_id.strip() or not password:
            st.error("Enter mobile number and password.")
        else:
            try:
                url = st.secrets["SUPABASE_URL"]
                key = st.secrets["SUPABASE_KEY"]
                secret = st.secrets["SUPABASE_SECRET_KEY"]

                

                # Server-side Admin Gmail / Manager mobile lookup
                admin_client = create_client(url, secret)

                if "@" in login_id:
                    result = (
                        admin_client.table("profiles")
                        .select(
                            "id,email,role,active,full_name,mobile"
                        )
                        .eq("email", login_id.strip().lower())
                        .limit(1)
                        .execute()
                    )
                else:
                    result = (
                        admin_client.table("profiles")
                        .select(
                            "id,email,role,active,full_name,mobile"
                        )
                        .eq("mobile", login_id.strip())
                        .limit(1)
                        .execute()
                    )
                        
                if not result.data:
                    st.error("Invalid Gmail/mobile number or password.")
                else:
                    profile = result.data[0]

                    profile_role = str(
                        profile.get("role", "")
                    ).strip().lower()

                    login_is_email = "@" in login_id

                    if login_is_email and profile_role != "admin":
                        st.error("Please use Admin Gmail for Admin login.")

                    elif not login_is_email and profile_role != "manager":
                        st.error("Please use Manager mobile number for Manager login.")

                    elif not profile["active"]:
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
                            st.session_state.user_role = (
                                str(profile["role"]).strip().lower()
                            )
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
        st.write("DEBUG ROLE:", repr(st.session_state.user_role))
        st.write(
        "DEBUG ADMIN CHECK:",
        str(st.session_state.user_role).strip().lower() == "admin"
           )
        if str(st.session_state.user_role).strip().lower() == "admin":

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
                emp_result = (
                    supabase.table("employees")
                    .select("id,employee_name,employee_type,active")
                    .eq("active", True)
                    .execute()
                )

                loc_result = (
                    supabase.table("locations")
                    .select("id,name")
                    .eq("active", True)
                    .execute()
                )

                employees = {
                    str(e["id"]): e for e in emp_result.data
                }

                locations = {
                    str(l["id"]): l["name"] for l in loc_result.data
                }

                
                duty_result = (
                    supabase.table("duty_roster")
                    .select(
                        "id,duty_date,employee_id,location_id,shift"
                    )
                    .eq("duty_date", selected_date.isoformat())
                    .execute()
                )

                child_result = (
                    supabase.table("duty_roster_locations")
                    .select("duty_roster_id,location_id")
                    .execute()
                )

                child_locations = {}
                for item in child_result.data:
                    key = str(item["duty_roster_id"])
                    child_locations.setdefault(key, []).append(
                        str(item["location_id"])
                    )

                
                off_result = (
                    supabase.table("weekly_off")
                    .select("employee_id,weekday")
                    .execute()
                )

                odc_off_result = (
    supabase.table("odc_daily_off")
    .select("employee_id,off_date")
    .eq("off_date", selected_date.isoformat())
    .execute()
    )
                leave_result = (
                    supabase.table("leaves")
                    .select("employee_id,from_date,to_date")
                    .execute()
                )

                duties_by_employee = {}
                for duty in duty_result.data:
                    emp_id = str(duty["employee_id"])
                    duties_by_employee[emp_id] = duty

                leave_ids = set()
                for leave in leave_result.data:
                    if (
                        leave["from_date"]
                        <= selected_date.isoformat()
                        <= leave["to_date"]
                    ):
                        leave_ids.add(str(leave["employee_id"]))

                off_ids = set()
                for item in off_result.data:
                    if item["weekday"] == selected_date.weekday():
                        off_ids.add(str(item["employee_id"]))

                odc_off_ids = {
    str(item["employee_id"])
    for item in odc_off_result.data
                }
                
                roster_rows = []

                for emp_id, employee in employees.items():

                    duty = duties_by_employee.get(emp_id)

                    # PRIORITY 1: Assigned duty
                    if duty:
                        ids = child_locations.get(
                            str(duty["id"]), []
                        )

                        if not ids:
                            ids = [str(duty["location_id"])]

                        names = [
                            locations[x]
                            for x in ids if x in locations
                        ]

                        location_name = " and ".join(names)
                        shift_name = duty["shift"]

                        priority = (
                            0 if employee["employee_type"] == "regular"
                            else 1
                        )

                    # PRIORITY 2: Weekly OFF or ODC date-wise OFF
                    elif emp_id in off_ids or emp_id in odc_off_ids:
                        location_name = "W/OFF"
                        shift_name = "W/OFF"
                        priority = 2

                    # PRIORITY 3: Leave
                    elif emp_id in leave_ids:
                        location_name = "LEAVE"
                        shift_name = "LEAVE"
                        priority = 3

                    # PRIORITY 4: Normal / no duty
                    else:
                        location_name = ""
                        shift_name = ""

                        priority = (
                            0 if employee["employee_type"] == "regular"
                            else 1
                        )

                    roster_rows.append({
                        "priority": priority,
                        "employee_id": emp_id,
                        "S.NO": 0,
                        "NAMES": employee["employee_name"],
                        "LOCATION": location_name,
                        "SHIFT": shift_name
                    })

                roster_rows.sort(
                    key=lambda x: (
                        x["priority"],
                        int(x["employee_id"])
                    )
                )
                

                roster_rows.sort(
                    key=lambda x: (
                        x["priority"],
                        int(x["employee_id"])
                    )
      )
for number, row in enumerate(roster_rows, 1):
                    row["S.NO"] = number

                st.markdown(
                    "**NAMASTE SIR MOBILE CANTEEN DUTY ROTA ON "
                    + selected_date.strftime("%d/%m/%Y")
                    + "**"
                )

                display_rows = [
                    {
                        "S.NO": r["S.NO"],
                        "NAMES": r["NAMES"],
                        "LOCATION": r["LOCATION"],
                        "SHIFT": r["SHIFT"]
                    }
                    for r in roster_rows
                ]

                
                st.dataframe(
                    display_rows,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "S.NO": st.column_config.NumberColumn(
                            "S.NO",
                            width="small"
                        ),
                        "NAMES": st.column_config.TextColumn(
                            "NAMES",
                            width="medium"
                        ),
                        "LOCATION": st.column_config.TextColumn(
                            "LOCATION",
                            width="large"
                        ),
                        "SHIFT": st.column_config.TextColumn(
                            "SHIFT",
                            width="small"
                        )
                    }
                )
                

                st.caption(
                    f"Active employees: {len(roster_rows)}"
                )

                st.divider()
                st.subheader("➖ Remove Duty for Selected Date")

                employees_with_duty = [
                    r for r in roster_rows
                    if r["employee_id"] in duties_by_employee
                ]

                if employees_with_duty:

                    remove_options = {
                        r["NAMES"]: r["employee_id"]
                        for r in employees_with_duty
                    }

                    remove_name = st.selectbox(
                        "Select Employee",
                        list(remove_options.keys()),
                        key="remove_daily_employee"
                    )

                    confirm_remove = st.checkbox(
                        "Confirm removal from this date only",
                        key="confirm_daily_remove"
                    )

                    if st.button("Remove This Date's Duty"):

                        if not confirm_remove:
                            st.warning("Please confirm removal.")
                        else:
                            remove_id = remove_options[remove_name]

                            try:
                                (
                                    supabase.table("duty_roster")
                                    .delete()
                                    .eq(
                                        "duty_date",
                                        selected_date.isoformat()
                                    )
                                    .eq(
                                        "employee_id",
                                        int(remove_id)
                                    )
                                    .execute()
                                )

                                st.success(
                                    "Duty removed from this date. "
                                    "Employee Master and other dates "
                                    "are unchanged."
                                )
                                st.rerun()

                            except Exception:
                                st.error("Could not remove this duty.")

                else:
                    st.info(
                        "No saved duty entries to remove for this date."
                    )

            except Exception:
                st.error(
                    "Could not load the daily roster. "
                    "Please check Supabase permissions."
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

            
            st.subheader("🛠️ Admin Duty Correction")

            if employee_options and location_options:

                with st.form("admin_duty_correction_form"):

                    correction_date = st.date_input(
                        "Correction Date",
                        value=selected_date,
                        key="admin_correction_date"
                    )

                    correction_employee = st.selectbox(
                        "Select Employee",
                        list(employee_options.keys()),
                        key="admin_correction_employee"
                    )

                    correction_first = st.selectbox(
                        "First Location",
                        list(location_options.keys()),
                        key="admin_correction_first"
                    )

                    correction_second = st.selectbox(
                        "Second Location (Optional)",
                        ["None"] + list(location_options.keys()),
                        key="admin_correction_second"
                    )

                    correction_shift = st.selectbox(
                        "Select Shift",
                        shift_options,
                        key="admin_correction_shift"
                    )

                    confirm_override = st.checkbox(
                        "I confirm this duty should replace LEAVE/W/OFF for this date.",
                        key="admin_correction_confirm"
                    )

                    save_correction = st.form_submit_button(
                        "Save Admin Duty Correction",
                        use_container_width=True
                    )

                if save_correction:

                    if not confirm_override:
                        st.warning(
                            "Please confirm the correction first."
                        )

                    else:
                        correction_employee_id = employee_options[
                            correction_employee
                        ]

                        correction_first_id = location_options[
                            correction_first
                        ]

                        correction_second_id = (
                            location_options[correction_second]
                            if correction_second != "None"
                            else None
                        )

                        if correction_second_id == correction_first_id:
                            st.error(
                                "First and second locations must be different."
                            )

                        else:
                            try:
                                existing_correction = (
                                    supabase.table("duty_roster")
                                    .select("id")
                                    .eq(
                                        "duty_date",
                                        correction_date.isoformat()
                                    )
                                    .eq(
                                        "employee_id",
                                        correction_employee_id
                                    )
                                    .execute()
                                )

                                if len(existing_correction.data) > 1:
                                    st.error(
                                        "Multiple duty records found. "
                                        "Please check this employee's records."
                                    )

                                else:
                                    if existing_correction.data:

                                        correction_duty_id = (
                                            existing_correction.data[0]["id"]
                                        )

                                        supabase.table(
                                            "duty_roster"
                                        ).update({
                                            "location_id": correction_first_id,
                                            "shift": correction_shift
                                        }).eq(
                                            "id",
                                            correction_duty_id
                                        ).execute()

                                        supabase.table(
                                            "duty_roster_locations"
                                        ).delete().eq(
                                            "duty_roster_id",
                                            correction_duty_id
                                        ).execute()

                                    else:

                                        new_correction = (
                                            supabase.table("duty_roster")
                                            .insert({
                                                "duty_date": correction_date.isoformat(),
                                                "employee_id": correction_employee_id,
                                                "location_id": correction_first_id,
                                                "shift": correction_shift
                                            })
