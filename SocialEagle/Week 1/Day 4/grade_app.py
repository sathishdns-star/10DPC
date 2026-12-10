# grade_app.py
# Streamlit version of the Day 2 Student Grade Manager.
# Run with:  streamlit run grade_app.py   (not: python grade_app.py)

import math

import pandas as pd
import streamlit as st

# ---- Page setup: browser tab title, icon, and layout width ----
st.set_page_config(page_title="Student Grade Manager", page_icon="🎓", layout="centered")

# ---- Valid mark range, kept in one place ----
MIN_MARK = 0
MAX_MARK = 100

# ---- Light Liquid Glass style (iOS-inspired): frosted panels on a soft light background ----
# Light background with dark text, so typed text and messages are easy to read.
# Streamlit reruns this on every interaction, so the styling stays on the page.
GLASS_CSS = """
/* Background: soft pastel light behind the frosted panels */
.stApp {
    background:
        radial-gradient(circle at 12% 18%, rgba(196,181,253,0.85), transparent 40%),
        radial-gradient(circle at 88% 26%, rgba(125,211,252,0.80), transparent 42%),
        radial-gradient(circle at 50% 95%, rgba(251,207,232,0.85), transparent 45%),
        linear-gradient(160deg, #eef2ff 0%, #e0e7ff 50%, #f0f9ff 100%);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Roboto, sans-serif;
    color: #0f172a;
}
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

/* Text: dark and easy to read on the light background */
h1, h2, h3, p, label, [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] {
    color: #0f172a !important;
}
h1 { font-weight: 700; letter-spacing: -0.02em; }

/* Frosted glass panels: form, metric cards, table, bordered containers */
[data-testid="stForm"],
[data-testid="stMetric"],
[data-testid="stDataFrame"],
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.60) !important;
    backdrop-filter: blur(24px) saturate(160%);
    -webkit-backdrop-filter: blur(24px) saturate(160%);
    border: 1px solid rgba(255,255,255,0.90) !important;
    border-radius: 24px !important;
    box-shadow: 0 8px 32px rgba(30,41,59,0.12), inset 0 1px 0 rgba(255,255,255,0.9);
}
[data-testid="stForm"] { padding: 1.25rem 1.25rem 0.75rem 1.25rem; }
[data-testid="stMetric"] { padding: 1rem 1.2rem; }
[data-testid="stMetricLabel"] p { color: #334155 !important; }
[data-testid="stMetricValue"] { color: #0f172a !important; font-weight: 700; }

/* Input fields: keep Streamlit's white boxes, make the typed text dark */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    color: #0f172a !important;
    -webkit-text-fill-color: #0f172a !important;
    caret-color: #0f172a;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stNumberInput"] input::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
}
[data-testid="InputInstructions"] { color: #475569 !important; }

/* Submit button: solid blue glass pill with white text */
[data-testid="stFormSubmitButton"] button,
.stButton > button {
    background: linear-gradient(135deg, #3b82f6, #6366f1) !important;
    color: #ffffff !important;
    border: 1px solid rgba(255,255,255,0.6) !important;
    border-radius: 999px !important;
    font-weight: 600;
    padding: 0.5rem 1.6rem;
    box-shadow: 0 4px 16px rgba(59,130,246,0.35);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stFormSubmitButton"] button:hover,
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(59,130,246,0.45);
}
[data-testid="stFormSubmitButton"] button p { color: #ffffff !important; }

/* Messages: light glass cards with dark text */
[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background: rgba(255,255,255,0.80) !important;
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border-radius: 18px !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span { color: #0f172a !important; }

/* Divider */
hr { border-color: rgba(15,23,42,0.15) !important; }
"""
st.markdown(f"<style>{GLASS_CSS}</style>", unsafe_allow_html=True)


def get_grade(mark):
    """Turn a mark into a letter grade (A to E). Same as Day 2. Boundaries are inclusive."""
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


# ---- Validation rules, kept in one place ----
MAX_NAME_LENGTH = 40        # longest name allowed, so the table stays neat
MAX_STUDENTS = 100          # the class size limit
MAX_DECIMAL_PLACES = 2      # e.g. 89.5 is fine, 89.123 is not
NAME_SYMBOLS = " .'-"       # letters from any language are allowed, plus these symbols


# ---- Session state: the student list and form values survive Streamlit's reruns ----
# Streamlit runs this whole file again on every click. A plain students = [] would reset
# the list each time. st.session_state keeps the data for this browser session.
if "students" not in st.session_state:
    st.session_state.students = []       # each student is {"id", "name", "mark"}
if "next_id" not in st.session_state:
    st.session_state.next_id = 1         # the next permanent ID to hand out
if "feedback" not in st.session_state:
    st.session_state.feedback = None     # message from the add form
if "new_name" not in st.session_state:
    st.session_state.new_name = ""       # the Name box in the add form
if "new_mark" not in st.session_state:
    st.session_state.new_mark = None     # the Mark box in the add form
if "edit_feedback" not in st.session_state:
    st.session_state.edit_feedback = None  # message from the edit/delete section
if "edit_choice" not in st.session_state:
    st.session_state.edit_choice = None    # the ID of the student picked for editing
if "edit_name" not in st.session_state:
    st.session_state.edit_name = ""
if "edit_mark" not in st.session_state:
    st.session_state.edit_mark = None
if "picker_version" not in st.session_state:
    st.session_state.picker_version = 0  # changing this rebuilds the dropdown, so new names show


def clean_name(raw):
    """Trim the ends and squeeze repeated spaces: '  Priya   S ' becomes 'Priya S'."""
    return " ".join(raw.split())


def find_student(name):
    """Return the stored student with this name (ignoring capitals and spacing), or None."""
    key = clean_name(name).casefold()
    for student in st.session_state.students:
        if student["name"].casefold() == key:
            return student
    return None


def csv_cell(text):
    """Wrap a value in quotes if it contains a comma or a quote, so the CSV columns stay correct."""
    if any(ch in text for ch in ',"'):
        return '"' + text.replace('"', '""') + '"'
    return text


def option_label(student):
    """The text shown in the dropdown. It includes the name, so a rename changes the text."""
    return f"{student['name']}  (#{student['id']})"


def picked_student():
    """Return the student chosen in the dropdown, or None if nothing valid is chosen.
    Matching is done on the ID as text, so it works however the dropdown returns the value."""
    choice = st.session_state.edit_choice
    if choice is None:
        return None
    for student in st.session_state.students:
        if str(student["id"]) == str(choice):
            return student
    return None


def validate_student(raw_name, raw_mark, ignore=None):
    """Check the name and mark. Returns (name, mark, None) if valid,
    or (None, None, error message) if not. The first failing check wins.
    ignore is the student being edited: their own current name is not a duplicate."""
    name = clean_name(raw_name)

    # ---- Name checks ----
    if name == "":
        return None, None, "Please enter a name."
    if len(name) > MAX_NAME_LENGTH:
        return None, None, f"The name is too long. Keep it under {MAX_NAME_LENGTH} characters."
    if not all(ch.isalpha() or ch in NAME_SYMBOLS for ch in name):
        return None, None, "The name can only contain letters, spaces, dots, apostrophes and hyphens."
    existing = find_student(name)
    if existing is not None and existing is not ignore:
        return None, None, f"'{existing['name']}' is already in the list. Names must be unique."

    # ---- Class size check (only when adding a new student) ----
    if ignore is None and len(st.session_state.students) >= MAX_STUDENTS:
        return None, None, f"The class is full ({MAX_STUDENTS} students). No more can be added."

    # ---- Mark checks ----
    if raw_mark is None:
        return None, None, "Please enter a mark."
    if not math.isfinite(raw_mark):
        return None, None, "That is not a valid mark."
    if not (MIN_MARK <= raw_mark <= MAX_MARK):
        return None, None, f"Marks must be between {MIN_MARK} and {MAX_MARK}."
    if round(raw_mark, MAX_DECIMAL_PLACES) != raw_mark:
        return None, None, f"Use at most {MAX_DECIMAL_PLACES} decimal places for the mark."

    return name, raw_mark, None


def show_feedback(key):
    """Show a stored message once (green for success, red for error), then clear it."""
    feedback = st.session_state.get(key)
    if feedback:
        kind, text = feedback
        if kind == "error":
            st.error(text)
        else:
            st.success(text)
        st.session_state[key] = None


# ---- Add form callback ----
def handle_add():
    """Runs when Add is pressed, before the page redraws.
    On an error, the typed name and mark stay in the boxes so the user can fix them.
    On success, the student is saved with a new ID and the boxes are cleared."""
    name, mark, error = validate_student(st.session_state.new_name, st.session_state.new_mark)
    if error:
        st.session_state.feedback = ("error", error)
        return

    st.session_state.students.append({"id": st.session_state.next_id, "name": name, "mark": mark})
    st.session_state.next_id += 1
    st.session_state.feedback = ("success", f"Added {name}: {mark:g} ({get_grade(mark)})")
    st.session_state.new_name = ""
    st.session_state.new_mark = None


# ---- Edit/delete callbacks ----
def load_selected_student():
    """Runs when a student is picked: copies their name and mark into the edit boxes."""
    student = picked_student()
    if student is None:
        st.session_state.edit_name = ""
        st.session_state.edit_mark = None
    else:
        st.session_state.edit_name = student["name"]
        st.session_state.edit_mark = student["mark"]


def on_pick():
    """Runs when a different student is chosen in the dropdown."""
    label = st.session_state.get(f"edit_pick_{st.session_state.picker_version}")
    chosen = next((s for s in st.session_state.students if option_label(s) == label), None)
    st.session_state.edit_choice = chosen["id"] if chosen else None
    load_selected_student()


def handle_save_edit():
    """Runs when Save changes is pressed. Validates like an add, but ignores the student's own name."""
    student = picked_student()
    if student is None:
        return
    name, mark, error = validate_student(st.session_state.edit_name, st.session_state.edit_mark, ignore=student)
    if error:
        st.session_state.edit_feedback = ("error", error)
        return

    student["name"] = name
    student["mark"] = mark
    st.session_state.edit_feedback = ("success", f"Saved {name}: {mark:g} ({get_grade(mark)})")
    st.session_state.picker_version += 1   # rebuild the dropdown so the new name shows


def handle_delete():
    """Runs when Delete is pressed. Removes the picked student and clears the edit section."""
    student = picked_student()
    if student is None:
        return
    st.session_state.students = [s for s in st.session_state.students if s["id"] != student["id"]]
    st.session_state.edit_choice = None
    st.session_state.picker_version += 1   # rebuild the dropdown with nothing selected
    load_selected_student()  # empties the edit boxes
    st.session_state.edit_feedback = ("success", f"Deleted {student['name']}.")


# ---- Heading ----
st.title("🎓 Student Grade Manager")
st.caption("Add students, see their grades, and check the class figures at a glance.")

# ---- Add-student form ----
# No clear_on_submit: the form keeps the typed values, and handle_add() clears them on success.
with st.form("add_student"):
    st.text_input("Student Name", key="new_name", placeholder="e.g. Priya")
    st.number_input(
        "Mark",
        key="new_mark",
        step=1.0,
        placeholder=f"{MIN_MARK} to {MAX_MARK}",
    )
    st.form_submit_button("Add student", on_click=handle_add)

show_feedback("feedback")

# ---- Results: table and class figures ----
students = st.session_state.students

if students:
    st.subheader("Results")

    # Marks are shown as text so 92.0 prints as 92.
    rows = [
        {"Student Name": s["name"], "Mark": f"{s['mark']:g}", "Grade": get_grade(s["mark"])}
        for s in students
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True)

    # ---- Export: a CSV file that opens in Excel, Google Sheets or Numbers ----
    export_lines = ["Student Name,Mark,Grade"]
    for s in students:
        export_lines.append(f"{csv_cell(s['name'])},{s['mark']:g},{get_grade(s['mark'])}")
    csv_bytes = "\n".join(export_lines).encode("utf-8-sig")  # utf-8-sig keeps accents and Tamil letters readable in Excel
    st.download_button(
        "Download as CSV",
        data=csv_bytes,
        file_name="student_grades.csv",
        mime="text/csv",
    )

    marks = [s["mark"] for s in students]
    average = sum(marks) / len(marks)

    col1, col2, col3 = st.columns(3)
    col1.metric("Class average", f"{average:.1f}")
    col2.metric("Highest", f"{max(marks):g}")
    col3.metric("Lowest", f"{min(marks):g}")

    # ---- Edit or delete a student ----
    st.subheader("Edit or delete a student")
    current = picked_student()
    if current is None:
        st.session_state.edit_choice = None   # clear a stale choice
    with st.container(border=True):
        labels = [option_label(s) for s in students]
        position = students.index(current) if current is not None else None
        st.selectbox(
            "Choose a student",
            options=labels,
            index=position,
            placeholder="Select a student",
            key=f"edit_pick_{st.session_state.picker_version}",
            on_change=on_pick,
        )

        if picked_student() is not None:
            st.text_input("Student Name", key="edit_name")
            st.number_input("Mark", key="edit_mark", step=1.0, placeholder=f"{MIN_MARK} to {MAX_MARK}")
            col_save, col_delete = st.columns(2)
            col_save.button("Save changes", on_click=handle_save_edit, use_container_width=True)
            col_delete.button("Delete", on_click=handle_delete, use_container_width=True)

        show_feedback("edit_feedback")
else:
    st.info("No students yet. Add one above to see the results.")
