import streamlit as st


def get_grade(mark):
    if mark >= 90:
        return "A"
    elif mark >= 80:
        return "B"
    elif mark >= 70:
        return "C"
    elif mark >= 60:
        return "D"
    else:
        return "E"


def add_student(students, name, mark):
    """Validate and add a student. Returns (success, message)."""
    name = name.strip()
    if not name:
        return False, "Name cannot be empty."
    if mark is None:
        return False, "Mark cannot be empty."
    if not 0 <= mark <= 100:
        return False, "Mark must be between 0 and 100."

    grade = get_grade(mark)
    students.append({"name": name, "mark": mark, "grade": grade})
    return True, f"Added {name}: {mark:g} ({grade})"


def show_results(students):
    if not students:
        st.info("No students added yet. Add one using the form.", icon=":material/group_add:")
        return

    marks = [s["mark"] for s in students]
    average, highest, lowest = st.columns(3)
    average.metric("Average", f"{sum(marks) / len(marks):.1f}", border=True)
    highest.metric("Highest", f"{max(marks):g}", border=True)
    lowest.metric("Lowest", f"{min(marks):g}", border=True)

    st.table(
        [
            {"Name": s["name"], "Mark": f"{s['mark']:g}", "Grade": s["grade"]}
            for s in students
        ],
        hide_index=True,
    )


st.set_page_config(page_title="Student Grade Manager", page_icon=":material/school:", layout="wide")

# Streamlit reruns this file on every interaction, so the list must live in
# session_state. Like the console version, it is lost when the session ends.
if "students" not in st.session_state:
    st.session_state.students = []
students = st.session_state.students

st.title(":material/school: Student Grade Manager")
st.caption("Add student marks and see their grades.")

form_col, results_col = st.columns([1, 2], gap="large")

with form_col:
    st.subheader("Add student")
    # Inputs are cleared by hand after a successful add, so that a validation
    # error doesn't wipe what the user typed.
    if st.session_state.pop("clear_form", False):
        st.session_state.name = ""
        st.session_state.mark = None

    with st.form("add_student"):
        name = st.text_input("Student name", key="name", placeholder="e.g. Priya")
        mark = st.number_input(
            "Mark (0-100)", min_value=0.0, max_value=100.0, value=None,
            step=1.0, format="%g", key="mark", placeholder="e.g. 85",
        )
        submitted = st.form_submit_button(
            "Add student", type="primary", icon=":material/add:", width="stretch"
        )

    if submitted:
        success, message = add_student(students, name, mark)
        if success:
            st.session_state.clear_form = True
            st.session_state.added_message = message
            st.rerun()
        st.error(message)
    elif "added_message" in st.session_state:
        st.success(st.session_state.pop("added_message"))

    st.caption("A: 90+ · B: 80+ · C: 70+ · D: 60+ · E: below 60")

with results_col:
    st.subheader("Results")
    show_results(students)
