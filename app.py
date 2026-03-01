import streamlit as st
import pandas as pd
from datetime import datetime

# ================= CONFIG =================
STUDENTS_FILE = "students.xlsx"
ATTENDANCE_FILE = "attendance.xlsx"
QUIZ_FILE = "quizzes.xlsx"
QUIZ_RESULTS_FILE = "quiz_results.xlsx"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin_password"

SUBJECTS = ["Python", "Java", "DBMS", "CN", "OS", "AIML"]

# ================= COMMON HELPERS =================
def load_excel(file, columns):
    try:
        return pd.read_excel(file)
    except:
        return pd.DataFrame(columns=columns)

def save_excel(df, file):
    df.to_excel(file, index=False)

# ================= STUDENTS =================
def load_students():
    return load_excel(
        STUDENTS_FILE,
        ["student_id", "name", "branch", "class", "section", "password"]
    )

def save_students(df):
    save_excel(df, STUDENTS_FILE)

# ================= ATTENDANCE =================
def load_attendance():
    return load_excel(
        ATTENDANCE_FILE,
        ["date", "class", "section", "period", "student_id", "status"]
    )

def save_attendance(df):
    save_excel(df, ATTENDANCE_FILE)

# ================= QUIZ =================
def load_quizzes():
    return load_excel(
        QUIZ_FILE,
        ["quiz_id", "class", "subject", "question",
         "option_a", "option_b", "option_c", "option_d", "correct"]
    )

def save_quizzes(df):
    save_excel(df, QUIZ_FILE)

def load_quiz_results():
    return load_excel(
        QUIZ_RESULTS_FILE,
        ["student_id", "quiz_id", "subject", "score", "total", "date"]
    )

def save_quiz_results(df):
    save_excel(df, QUIZ_RESULTS_FILE)

# ================= LOGIN =================
def login_page():
    st.title("🔐 Login")

    username = st.text_input("Username / Student ID")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        # Admin
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            st.session_state.logged_in = True
            st.session_state.role = "admin"
            st.rerun()

        # Student
        students = load_students()
        student = students[
            (students["student_id"].astype(str) == username) &
            (students["password"] == password)
        ]

        if not student.empty:
            st.session_state.logged_in = True
            st.session_state.role = "student"
            st.session_state.student_id = student["student_id"].iloc[0]
            st.session_state.student_name = student["name"].iloc[0]
            st.rerun()
        else:
            st.error("Invalid login details")

# ================= ADMIN DASHBOARD =================
def admin_dashboard():
    st.sidebar.title("Admin Panel")
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    menu = [
        "Add Student",
        "Mark Attendance",
        "View Attendance",
        "Download Attendance",
        "Quiz",
        "View Quiz Results"
    ]

    choice = st.sidebar.selectbox("Menu", menu)
    students = load_students()

    # -------- ADD STUDENT --------
    if choice == "Add Student":
        st.subheader("➕ Add Student")

        sid = st.number_input("Student ID", min_value=1, step=1)
        name = st.text_input("Name")
        branch = st.text_input("Branch")
        year = st.selectbox("Class", [10, 11, 12, 13])
        section = st.text_input("Section")
        password = st.text_input("Password")

        if st.button("Add Student"):
            if sid in students["student_id"].values:
                st.error("Student already exists")
            else:
                students = pd.concat([students, pd.DataFrame([{
                    "student_id": sid,
                    "name": name,
                    "branch": branch,
                    "class": year,
                    "section": section,
                    "password": password
                }])], ignore_index=True)
                save_students(students)
                st.success("Student added successfully")

    # -------- MARK ATTENDANCE --------
    elif choice == "Mark Attendance":
        st.subheader("📋 Mark Attendance")

        attendance = load_attendance()
        date = st.date_input("Date", datetime.today())
        cls = st.selectbox("Class", sorted(students["class"].unique()))
        sec = st.selectbox(
            "Section",
            students[students["class"] == cls]["section"].unique()
        )
        period = st.selectbox("Period", [1,2,3,4,5,6,7])

        class_students = students[
            (students["class"] == cls) & (students["section"] == sec)
        ]

        records = []
        for _, s in class_students.iterrows():
            status = st.radio(
                f"{s['name']} ({s['student_id']})",
                ["Present", "Absent"],
                key=f"{s['student_id']}_{period}_{date}"
            )
            records.append({
                "date": str(date),
                "class": cls,
                "section": sec,
                "period": period,
                "student_id": s["student_id"],
                "status": status
            })

        if st.button("Save Attendance"):
            attendance = attendance[
                ~((attendance["date"] == str(date)) &
                  (attendance["class"] == cls) &
                  (attendance["section"] == sec) &
                  (attendance["period"] == period))
            ]
            attendance = pd.concat([attendance, pd.DataFrame(records)], ignore_index=True)
            save_attendance(attendance)
            st.success("Attendance saved")

    # -------- VIEW ATTENDANCE --------
    elif choice == "View Attendance":
        st.subheader("📊 Attendance Records")
        st.dataframe(load_attendance())

    # -------- DOWNLOAD ATTENDANCE --------
    elif choice == "Download Attendance":
        df = load_attendance()
        if not df.empty:
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", csv, "attendance.csv")
        else:
            st.info("No data available")

    # -------- QUIZ (SUBJECT-WISE) --------
    elif choice == "Quiz":
        st.subheader("🧠 Quiz Management")

        quizzes = load_quizzes()

        quiz_class = st.selectbox("Select Class", sorted(students["class"].unique()))
        subject = st.selectbox("Select Subject", SUBJECTS)

        quiz_id = f"{subject}_{quiz_class}"
        st.markdown(f"**Quiz ID:** `{quiz_id}`")

        question = st.text_input("Question")
        a = st.text_input("Option A")
        b = st.text_input("Option B")
        c = st.text_input("Option C")
        d = st.text_input("Option D")
        correct = st.selectbox("Correct Answer", ["A", "B", "C", "D"])

        if st.button("Add Question"):
            quizzes = pd.concat([quizzes, pd.DataFrame([{
                "quiz_id": quiz_id,
                "class": quiz_class,
                "subject": subject,
                "question": question,
                "option_a": a,
                "option_b": b,
                "option_c": c,
                "option_d": d,
                "correct": correct
            }])], ignore_index=True)
            save_quizzes(quizzes)
            st.success("Question added successfully")

    # -------- VIEW QUIZ RESULTS --------
    elif choice == "View Quiz Results":
        st.subheader("📊 Quiz Results")
        st.dataframe(load_quiz_results())

# ================= STUDENT DASHBOARD =================
def student_dashboard():
    st.sidebar.title("Student Panel")

    student_menu = ["Attendance", "Quiz"]
    student_choice = st.sidebar.selectbox("Menu", student_menu)

    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    sid = st.session_state.student_id
    st.title(f"Welcome, {st.session_state.student_name} (ID: {sid})")

    students = load_students()
    attendance = load_attendance()

    # -------- ATTENDANCE --------
    if student_choice == "Attendance":
        st.subheader("📋 Your Attendance")

        my_att = attendance[attendance["student_id"] == sid]
        if not my_att.empty:
            st.dataframe(my_att)
            total = len(my_att)
            present = len(my_att[my_att["status"] == "Present"])
            st.metric("Attendance %", f"{(present/total)*100:.2f}%")
        else:
            st.info("No attendance records")

    # -------- QUIZ --------
    elif student_choice == "Quiz":
        st.subheader("🧠 Quiz")

        my_class = students[students["student_id"] == sid]["class"].iloc[0]
        quizzes = load_quizzes()
        class_quizzes = quizzes[quizzes["class"] == my_class]

        if class_quizzes.empty:
            st.info("No quizzes available for your class")
            return

        subject = st.selectbox("Select Subject", class_quizzes["subject"].unique())
        subject_quiz = class_quizzes[class_quizzes["subject"] == subject]

        answers = {}
        for i, q in subject_quiz.iterrows():
            answers[i] = st.radio(
                q["question"],
                ["A", "B", "C", "D"],
                format_func=lambda x: q[f"option_{x.lower()}"],
                key=f"quiz_{i}"
            )

        if st.button("Submit Quiz"):
            score = sum(
                1 for i, q in subject_quiz.iterrows()
                if answers[i] == q["correct"]
            )

            results = load_quiz_results()
            results = pd.concat([results, pd.DataFrame([{
                "student_id": sid,
                "quiz_id": subject_quiz["quiz_id"].iloc[0],
                "subject": subject,
                "score": score,
                "total": len(subject_quiz),
                "date": datetime.today().strftime("%Y-%m-%d")
            }])], ignore_index=True)

            save_quiz_results(results)
            st.success(f"{subject} Quiz Score: {score}/{len(subject_quiz)}")

# ================= MAIN =================
def main():
    st.set_page_config("Student Management System", layout="wide")

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if st.session_state.logged_in:
        if st.session_state.role == "admin":
            admin_dashboard()
        else:
            student_dashboard()
    else:
        login_page()

if __name__ == "__main__":
    main()