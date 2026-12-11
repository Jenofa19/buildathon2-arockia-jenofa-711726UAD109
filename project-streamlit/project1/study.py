from datetime import date, timedelta
import streamlit as st

st.title("📚 Exam Study Planner")
st.write("Track your exam dates and automatically split your daily study hours by urgency and difficulty.")

# --- Initialize session state ---
if "subjects" not in st.session_state:
    today = date.today()
    st.session_state.subjects = [
        {"Subject": "Maths", "Exam Date": today + timedelta(days=5), "Difficulty": 3},
        {"Subject": "Physics", "Exam Date": today + timedelta(days=12), "Difficulty": 2},
        {"Subject": "CSE", "Exam Date": today + timedelta(days=20), "Difficulty": 2},
    ]

# --- Sidebar settings ---
with st.sidebar:
    st.header("⚙️ Settings")
    daily_hours = st.number_input("Total Daily Study Hours", min_value=1, max_value=24, value=4)
    
    st.divider()
    if st.button("🗑️ Clear All Subjects"):
        st.session_state.subjects = []
        st.rerun()

# --- Add a new subject ---
st.header("➕ Add Subject")
col1, col2, col3 = st.columns([2, 2, 1])
with col1:
    subject_name = st.text_input("Subject Name", placeholder="e.g., Chemistry")
with col2:
    exam_date = st.date_input("Exam Date", min_value=date.today())
with col3:
    difficulty = st.selectbox("Difficulty", [1, 2, 3], index=1, help="1 = Easy, 2 = Medium, 3 = Hard")

if st.button("Add Subject"):
    clean_name = subject_name.strip()
    if not clean_name:
        st.warning("Please enter a subject name.")
    # Prevent duplicate subjects
    elif any(s["Subject"].lower() == clean_name.lower() for s in st.session_state.subjects):
        st.error(f"**{clean_name}** is already in your schedule!")
    else:
        st.session_state.subjects.append({
            "Subject": clean_name.title(),
            "Exam Date": exam_date,
            "Difficulty": difficulty
        })
        st.success(f"Added {clean_name.title()}!")
        st.rerun()

# --- Calculate and display schedule ---
st.header("📅 Your Study Schedule")

if st.session_state.subjects:
    today = date.today()
    weights = []

    # Calculate urgency weight: Difficulty / Days Left
    for item in st.session_state.subjects:
        days_left = (item["Exam Date"] - today).days
        if days_left < 0:
            weights.append(0)
        else:
            weights.append(item["Difficulty"] / max(days_left, 1))

    total_weight = sum(weights)

    table_data = {
        "Subject": [],
        "Exam Date": [],
        "Days Left": [],
        "Difficulty": [],
        "Daily Hours": []
    }

    diff_labels = {1: "Easy ⭐", 2: "Medium ⭐⭐", 3: "Hard ⭐⭐⭐"}

    for i, item in enumerate(st.session_state.subjects):
        days_left = (item["Exam Date"] - today).days
        hours = (weights[i] / total_weight) * daily_hours if total_weight > 0 else 0

        table_data["Subject"].append(item["Subject"])
        table_data["Exam Date"].append(str(item["Exam Date"]))
        table_data["Days Left"].append(max(days_left, 0))
        table_data["Difficulty"].append(diff_labels[item["Difficulty"]])
        table_data["Daily Hours"].append(f"{hours:.2f} hrs")

    # --- Top Summary Metrics ---
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Subjects", len(st.session_state.subjects))
    m2.metric("Next Exam In", f"{min(table_data['Days Left'])} days")
    m3.metric("Daily Goal", f"{daily_hours} hrs")

    # --- Display Clean Table ---
    st.table(table_data)

    # --- Bar Chart (needs numeric values) ---
    chart_data = {
        "Subject": table_data["Subject"],
        "Daily Hours": [round((weights[i] / total_weight) * daily_hours, 2) if total_weight > 0 else 0 for i in range(len(weights))]
    }
    st.subheader("📊 Time Allocation Chart")
    st.bar_chart(chart_data, x="Subject", y="Daily Hours")

    # --- Delete a specific subject ---
    with st.expander("🗑️ Remove a Subject"):
        to_remove = st.selectbox("Select subject to remove", [s["Subject"] for s in st.session_state.subjects])
        if st.button("Remove Selected"):
            st.session_state.subjects = [s for s in st.session_state.subjects if s["Subject"] != to_remove]
            st.rerun()

else:
    st.info("No subjects added yet. Add a subject above to start planning!")
