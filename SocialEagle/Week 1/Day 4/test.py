import streamlit as st

st.title("Student Grade Manager")

# Function to calculate grade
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


# Initialize session state
if "students" not in st.session_state:
    st.session_state.students = []


# Form to add student details
with st.form("add_student", clear_on_submit=True):

    name = st.text_input("Student Name")

    mark = st.number_input(
        "Mark", min_value=0, max_value=100, step=1
    )

    submit = st.form_submit_button("Add Student")

    if submit:
        if name.strip() == "":
            st.error("Please enter the student name")
        else:
            grade = get_grade(mark)

            st.session_state.students.append({
                "Name": name.strip(),
                "Mark": mark,
                "Grade": grade
            })

            st.success("Student added successfully")


# Display student details
if st.session_state.students:

    st.subheader("Student Results")

    st.table(st.session_state.students)

    # Get all student marks
    marks = [student["Mark"]
             for student in st.session_state.students]

    # Calculate class results
    average = sum(marks) / len(marks)
    highest = max(marks)
    lowest = min(marks)

    st.subheader("Class Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Average", f"{average:.2f}")
    col2.metric("Highest", highest)
    col3.metric("Lowest", lowest)

else:
    st.info("Please add student details")