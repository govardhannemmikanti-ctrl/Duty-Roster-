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
                    .select("id,employee_name,employee_type")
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
                                            .execute()
                                        )

                                        if not new_correction.data:
                                            st.error(
                                                "Could not create the duty."
                                            )
                                            correction_duty_id = None

                                        else:
                                            correction_duty_id = (
                                                new_correction.data[0]["id"]
                                            )

                                    if correction_duty_id is not None:

                                        correction_locations = [{
                                            "duty_roster_id": correction_duty_id,
                                            "location_id": correction_first_id
                                        }]

                                        if correction_second_id is not None:
                                            correction_locations.append({
                                                "duty_roster_id": correction_duty_id,
                                                "location_id": correction_second_id
                                            })

                                        supabase.table(
                                            "duty_roster_locations"
                                        ).insert(
                                            correction_locations
                                        ).execute()

                                        st.success(
                                            "Admin duty correction saved successfully!"
                                        )

                                        st.rerun()

                            except Exception:
                                st.error(
                                    "Could not save the correction. "
                                    "Please check database permissions."
                                )

                
            else:
                st.warning(
                    "Please add active employees and locations first."
                )


            
            st.divider()
            st.subheader("➕ Add Second Location")

            with st.form("add_second_location_form"):
                second_duty_date = st.date_input(
                    "Select Duty Date",
                    value=selected_date,
                    key="second_location_date"
                )

                second_employee = st.selectbox(
                    "Select Employee",
                    list(employee_options.keys()),
                    key="second_location_employee"
                )

                second_location = st.selectbox(
                    "Select Second Location",
                    list(location_options.keys()),
                    key="second_location_name"
                )

                add_second = st.form_submit_button(
                    "Add Second Location"
                )

            if add_second:
                try:
                    employee_id = employee_options[second_employee]
                    location_id = location_options[second_location]

                    duty = (
                        supabase.table("duty_roster")
                        .select("id,location_id,shift")
                        .eq("duty_date", second_duty_date.isoformat())
                        .eq("employee_id", employee_id)
                        .limit(1)
                        .execute()
                    )

                    if not duty.data:
                        st.error(
                            "No saved duty found for this employee and date."
                        )
                    else:
                        duty_row = duty.data[0]
                        duty_id = duty_row["id"]

                        existing = (
                            supabase.table("duty_roster_locations")
                            .select("location_id")
                            .eq("duty_roster_id", duty_id)
                            .execute()
                        )

                        existing_ids = {
                            int(x["location_id"])
                            for x in existing.data
                        }

                        existing_ids.add(int(duty_row["location_id"]))

                        if location_id in existing_ids:
                            st.warning("This location is already assigned.")

                        elif len(existing_ids) >= 2:
                            st.warning(
                                "This employee already has two locations."
                            )

                        else:
                            missing_rows = [
                                {
                                    "duty_roster_id": duty_id,
                                    "location_id": loc_id
                                }
                                for loc_id in [
                                    duty_row["location_id"],
                                    location_id
                                ]
                                if int(loc_id) not in existing_ids
                            ]

                            supabase.table(
                                "duty_roster_locations"
                            ).insert(missing_rows).execute()

                            st.success(
                                "Second location added successfully. "
                                "The existing shift is unchanged."
                            )
                            st.rerun()

                except Exception as e:
                    st.error(f"Could not add the second location: {e}")

            st.divider()
            st.subheader("✏️ Admin Edit Existing Duty")

            edit_duties = (
                supabase.table("duty_roster")
                .select("id,duty_date,employee_id,location_id,shift")
                .eq("duty_date", selected_date.isoformat())
                .execute()
            )

            if edit_duties.data:
                employee_names = {
                    int(e["id"]): e["employee_name"]
                    for e in emp_result.data
    }
        

                location_names = {
                    int(l["id"]): l["name"]
                    for l in loc_result.data
                }

                edit_options = {
                    f'{employee_names.get(int(d["employee_id"]), "Unknown")} (Duty ID: {d["id"]})': d["id"]
                    for d in edit_duties.data
                }

                selected_edit = st.selectbox(
                    "Select Existing Duty",
                    list(edit_options.keys()),
                    key="edit_existing_duty"
                )

                edit_id = edit_options[selected_edit]

                edit_row = next(
                    d for d in edit_duties.data
                    if d["id"] == edit_id
                )

                old_child = (
                    supabase.table("duty_roster_locations")
                    .select("location_id")
                    .eq("duty_roster_id", edit_id)
                    .execute()
                )

                old_location_ids = [
                    int(x["location_id"])
                    for x in old_child.data
                ]

                old_location_ids = list(dict.fromkeys(
                    [int(edit_row["location_id"])] + old_location_ids
                ))

                old_second_id = next(
                    (x for x in old_location_ids
                     if x != int(edit_row["location_id"])),
                    None
                )

                location_options_list = list(location_names.values())

                first_default = location_names.get(
                    int(edit_row["location_id"])
                )

                second_default = (
                    location_names.get(old_second_id)
                    if old_second_id else "None"
                )

                with st.form("admin_edit_duty_form"):

                    edit_first = st.selectbox(
                        "First Location",
                        location_options_list,
                        index=location_options_list.index(first_default)
                    )

                    second_options = ["None"] + location_options_list

                    edit_second = st.selectbox(
                        "Second Location",
                        second_options,
                        index=(
                            second_options.index(second_default)
                            if second_default in second_options else 0
                        )
                    )

                    edit_shift = st.selectbox(
                        "Shift",
                        ["A", "D", "G", "Bk", "Bk2", "B", "C", "6:00pm"],
                        index=(
                            ["A", "D", "G", "Bk", "Bk2", "B", "C", "6:00pm"].index(
                                edit_row["shift"]
                            )
                            if edit_row["shift"] in
                            ["A", "D", "G", "Bk", "Bk2", "B", "C", "6:00pm"]
                            else 0
                        )
                    )

                    save_edit = st.form_submit_button(
                        "Save Duty Changes"
                    )

                if save_edit:

                    first_id = next(
                        k for k, v in location_names.items()
                        if v == edit_first
                    )

                    second_id = (
                        next(
                            k for k, v in location_names.items()
                            if v == edit_second
                        )
                        if edit_second != "None" else None
                    )

                    if second_id == first_id:
                        st.error("First and second locations must be different.")
                    else:
                        try:
                            (
                                supabase.table("duty_roster")
                                .update({
                                    "location_id": first_id,
                                    "shift": edit_shift
                                })
                                .eq("id", edit_id)
                                .execute()
                            )

                            (
                                supabase.table("duty_roster_locations")
                                .delete()
                                .eq("duty_roster_id", edit_id)
                                .execute()
                            )

                            new_locations = [
                                {
                                    "duty_roster_id": edit_id,
                                    "location_id": first_id
                                }
                            ]

                            if second_id is not None:
                                new_locations.append({
                                    "duty_roster_id": edit_id,
                                    "location_id": second_id
                                })

                            (
                                supabase.table("duty_roster_locations")
                                .insert(new_locations)
                                .execute()
                            )

                            st.success("Duty updated successfully!")
                            st.rerun()

                        except Exception:
                            st.error("Could not update duty. Please check permissions.")

            else:
                st.info("No existing duties for this selected date.")

            st.divider()
            
            st.divider()
            st.subheader("📅 Regular Staff Weekly OFF")

            weekday_options = {
                "Monday": 0,
                "Tuesday": 1,
                "Wednesday": 2,
                "Thursday": 3,
                "Friday": 4,
                "Saturday": 5,
                "Sunday": 6
            }

            regular_employees = {
                f'{e["employee_name"]} (ID: {e["id"]})': e["id"]
                for e in emp_result.data
                if (
                    e["employee_type"] == "regular"
                    and e["active"] == True
                )
            }
            if regular_employees:

                with st.form("weekly_off_form"):
                    off_employee = st.selectbox(
                        "Select Regular Employee",
                        list(regular_employees.keys())
                    )

                    off_weekday = st.selectbox(
                        "Select Weekly OFF Day",
                        list(weekday_options.keys())
                    )

                    save_weekly_off = st.form_submit_button(
                        "Save / Change Weekly OFF"
                    )

                if save_weekly_off:
                    try:
                        employee_id = regular_employees[off_employee]

                        existing_off = (
                            supabase.table("weekly_off")
                            .select("id")
                            .eq("employee_id", employee_id)
                            .limit(1)
                            .execute()
                        )

                        if existing_off.data:
                            supabase.table("weekly_off").update({
                                "weekday": weekday_options[off_weekday]
                            }).eq(
                                "employee_id", employee_id
                            ).execute()
                        else:
                            supabase.table("weekly_off").insert({
                                "employee_id": employee_id,
                                "weekday": weekday_options[off_weekday]
                            }).execute()

                        st.success("Weekly OFF saved successfully!")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Could not save Weekly OFF: {e}")

                st.divider()
                st.subheader("❌ Cancel Regular Staff Weekly OFF")

                try:
                    saved_offs = (
                        supabase.table("weekly_off")
                        .select("employee_id,weekday")
                        .execute()
                    )

                    saved_options = {}

                    for item in saved_offs.data:
                        for emp in emp_result.data:
                            if (
                                emp["id"] == item["employee_id"]
                                and emp["employee_type"] == "regular"
                            ):
                                day_name = next(
                                    day for day, number in weekday_options.items()
                                    if number == item["weekday"]
                                )

                                label = (
                                    f'{emp["employee_name"]} '
                                    f'(ID: {emp["id"]}) - {day_name}'
                                )

                                saved_options[label] = emp["id"]

                    if saved_options:
                        with st.form("cancel_weekly_off_form"):
                            cancel_employee = st.selectbox(
                                "Select Weekly OFF to Cancel",
                                list(saved_options.keys())
                            )

                            cancel_weekly_off = st.form_submit_button(
                                "Cancel Weekly OFF"
                            )

                        if cancel_weekly_off:
                            try:
                                supabase.table("weekly_off").delete().eq(
                                    "employee_id",
                                    saved_options[cancel_employee]
                                ).execute()

                                st.success("Weekly OFF cancelled successfully!")
                                st.rerun()

                            except Exception as e:
                                st.error(f"Could not cancel Weekly OFF: {e}")
                    else:
                        st.info("No regular staff Weekly OFF records found.")

                except Exception as e:
                    st.error(f"Could not load Weekly OFF records: {e}")

            else:
                st.info("No active regular employees found.")

            
            st.divider()
            st.subheader("📅 ODC Date-wise W/OFF")

            odc_employees = {
                f'{e["employee_name"]} (ID: {e["id"]})': e["id"]
                for e in emp_result.data
                if e["employee_type"] == "odc"
            }

            if odc_employees:

                with st.form("odc_daily_off_form"):
                    odc_employee = st.selectbox(
                        "Select ODC Employee",
                        list(odc_employees.keys())
                    )

                    odc_off_date = st.date_input(
                        "Select W/OFF Date",
                        value=tomorrow,
                        key="odc_off_date"
                    )

                    assign_odc_off = st.form_submit_button(
                        "Assign W/OFF"
                    )

                if assign_odc_off:
                    try:
                        employee_id = odc_employees[odc_employee]

                        existing_odc_off = (
                            supabase.table("odc_daily_off")
                            .select("id")
                            .eq("employee_id", employee_id)
                            .eq("off_date", odc_off_date.isoformat())
                            .execute()
                        )

                        if existing_odc_off.data:
                            st.warning("W/OFF is already assigned for this date.")
                        else:
                            supabase.table("odc_daily_off").insert({
                                "employee_id": employee_id,
                                "off_date": odc_off_date.isoformat()
                            }).execute()

                            st.success("ODC W/OFF assigned successfully!")
                            st.rerun()

                    except Exception as e:
                        st.error(f"Could not assign ODC W/OFF: {e}")

                st.divider()
                st.subheader("❌ Cancel ODC Date-wise W/OFF")

                try:
                    odc_off_records = (
                        supabase.table("odc_daily_off")
                        .select("id,employee_id,off_date")
                        .order("off_date", desc=True)
                        .execute()
                    )

                    odc_cancel_options = {}

                    for item in odc_off_records.data:
                        for emp in emp_result.data:
                            if (
                                emp["id"] == item["employee_id"]
                                and emp["employee_type"] == "odc"
                            ):
                                label = (
                                    f'{emp["employee_name"]} - '
                                    f'{item["off_date"]}'
                                )
                                odc_cancel_options[label] = item["id"]

                    if odc_cancel_options:
                        with st.form("cancel_odc_off_form"):
                            cancel_odc_off = st.selectbox(
                                "Select ODC W/OFF to Cancel",
                                list(odc_cancel_options.keys())
                            )

                            cancel_odc_button = st.form_submit_button(
                                "Cancel ODC W/OFF"
                            )

                        if cancel_odc_button:
                            supabase.table("odc_daily_off").delete().eq(
                                "id",
                                odc_cancel_options[cancel_odc_off]
                            ).execute()

                            st.success("ODC W/OFF cancelled successfully!")
                            st.rerun()
                    else:
                        st.info("No ODC W/OFF records found.")
                except Exception as e:
                    st.error(f"Could not load ODC W/OFF records: {e}")

            st.info("No active ODC employees found.")

            st.divider()
            st.subheader("📅 Assign Employee Leave")
            all_employee_options = {
                f'{e["employee_name"]} (ID: {e["id"]})': e["id"]
                for e in emp_result.data
            }

            if all_employee_options:

                with st.form("assign_employee_leave_form"):

                    leave_employee = st.selectbox(
                        "Select Employee",
                        list(all_employee_options.keys())
                    )

                    leave_from_date = st.date_input(
                        "Leave From Date",
                        value=tomorrow,
                        key="leave_from_date"
                    )

                    leave_to_date = st.date_input(
                        "Leave To Date",
                        value=tomorrow,
                        key="leave_to_date"
                    )

                    save_leave = st.form_submit_button(
                        "Save Employee Leave"
                    )

                
                if save_leave:

                    if leave_to_date < leave_from_date:
                        st.error("To Date cannot be before From Date.")

                    else:
                        try:
                            employee_id = all_employee_options[leave_employee]

                            existing_leaves = (
                                supabase.table("leaves")
                                .select("from_date,to_date")
                                .eq("employee_id", employee_id)
                                .execute()
                            )

                            overlap = any(
                                leave_from_date.isoformat() <= item["to_date"]
                                and leave_to_date.isoformat() >= item["from_date"]
                                for item in existing_leaves.data
                            )

                            if overlap:
                                st.warning(
                                    "This employee already has leave "
                                    "during the selected dates."
                                )
                            else:
                                supabase.table("leaves").insert({
                                    "employee_id": employee_id,
                                    "from_date": leave_from_date.isoformat(),
                                    "to_date": leave_to_date.isoformat()
                                }).execute()

                                st.success("Employee leave saved successfully!")
                                st.rerun()

                        except Exception as e:
                            st.error(f"Could not save leave: {e}")

            else:
                st.info("No active employees found.")
                        

            st.divider()
            st.subheader("❌ Cancel Employee Leave")

            try:
                leave_records = (
                    supabase.table("leaves")
                    .select("id,employee_id,from_date,to_date")
                    .order("from_date", desc=True)
                    .execute()
                )

                leave_options = {}

                for item in leave_records.data:
                    for emp in emp_result.data:
                        if emp["id"] == item["employee_id"]:
                            label = (
                                f'{emp["employee_name"]} - '
                                f'{item["from_date"]} to {item["to_date"]}'
                            )
                            leave_options[label] = item["id"]

                if leave_options:

                    with st.form("cancel_employee_leave_form"):
                        cancel_leave = st.selectbox(
                            "Select Leave to Cancel",
                            list(leave_options.keys())
                        )

                        cancel_leave_button = st.form_submit_button(
                            "Cancel Employee Leave"
                        )

                    if cancel_leave_button:
                        supabase.table("leaves").delete().eq(
                            "id",
                            leave_options[cancel_leave]
                        ).execute()

                        st.success("Employee leave cancelled successfully!")
                        st.rerun()

                else:
                    st.info("No employee leave records found.")

            except Exception as e:
                st.error(f"Could not load employee leave records: {e}")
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

            
            with st.expander("✏️ Edit Employee Details"):

                try:
                    edit_result = (
                        supabase.table("employees")
                        .select("id,employee_name,mobile,employee_type")
                        .eq("active", True)
                        .order("employee_name")
                        .execute()
                    )

                    edit_employees = {
                        f'{e["employee_name"]} (ID: {e["id"]})': e
                        for e in edit_result.data
                    }

                    if edit_employees:

                        selected_edit_name = st.selectbox(
                            "Select Employee to Edit",
                            list(edit_employees.keys()),
                            key="edit_employee_select"
                        )

                        selected_edit_employee = edit_employees[
                            selected_edit_name
                        ]

                        with st.form("edit_employee_form"):

                            edited_name = st.text_input(
                                "Employee Name",
                                value=selected_edit_employee["employee_name"]
                            )

                            edited_mobile = st.text_input(
                                "Mobile Number",
                                value=selected_edit_employee.get("mobile") or ""
                            )

                            edited_type = st.selectbox(
                                "Employee Type",
                                ["regular", "odc"],
                                index=(
                                    0 if selected_edit_employee["employee_type"]
                                    == "regular" else 1
                                )
                            )

                            save_employee_changes = st.form_submit_button(
                                "Save Employee Changes"
                            )

                        if save_employee_changes:

                            if not edited_name.strip():
                                st.error("Enter employee name.")

                            else:
                                try:
                                    supabase.table("employees").update({
                                        "employee_name": edited_name.strip(),
                                        "mobile": edited_mobile.strip() or None,
                                        "employee_type": edited_type
                                    }).eq(
                                        "id",
                                        selected_edit_employee["id"]
                                    ).execute()

                                    st.success(
                                        "Employee details updated successfully!"
                                    )
                                    st.rerun()

                                except Exception as e:
                                    st.error(
                                        f"Could not update employee: {e}"
                                    )

                    else:
                        st.info("No active employees found.")

                except Exception as e:
                    st.error(f"Could not load employees: {e}")
                    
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
        
