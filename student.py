import streamlit as st
import pandas as pd
import pymongo
import plotly.express as px
import numpy as np

# ------------------- MongoDB Connection -------------------
client = pymongo.MongoClient(
    "mongodb+srv://Asfaq:123@cluster0.w9t0dag.mongodb.net/student_performance?retryWrites=true&w=majority"
)
db = client["student_performance"]
students_col = db["students_subjects"]

# ------------------- Functions -------------------

def add_student_subject_data():
    st.subheader("Add / Update Student Performance")
    roll = st.text_input("Roll No")
    name = st.text_input("Name")
    
    num_subjects = st.number_input("Number of Subjects", min_value=1, max_value=10, value=3)
    subjects = {}
    
    for i in range(num_subjects):
        st.markdown(f"**Subject {i+1} Details**")
        sub_name = st.text_input(f"Subject Name {i+1}", key=f"sub_{i}")
        att = st.number_input(f"Attendance (%) in {sub_name}", min_value=0, max_value=100, key=f"att_{i}")
        cat1 = st.number_input(f"CAT1 Marks (out of 60) in {sub_name}", min_value=0, max_value=60, key=f"cat1_{i}")
        cat2 = st.number_input(f"CAT2 Marks (out of 60) in {sub_name}", min_value=0, max_value=60, key=f"cat2_{i}")
        cat1_scaled = (cat1 / 60) * 100
        cat2_scaled = (cat2 / 60) * 100
        subjects[sub_name] = {"attendance": att, "CAT1": cat1_scaled, "CAT2": cat2_scaled}
    
    if st.button("Save Student Data"):
        # Check if student exists
        if students_col.find_one({"roll": roll}):
            students_col.update_one({"roll": roll}, {"$set": {"name": name, "subjects": subjects}})
            st.success(f"✅ Student {name} updated successfully!")
        else:
            students_col.insert_one({"roll": roll, "name": name, "subjects": subjects})
            st.success(f"✅ Student {name} added successfully!")

def analyze_student():
    st.subheader("Analyze Student Performance")
    all_students = list(students_col.find({}, {"_id": 0, "roll": 1, "name": 1}))
    if not all_students:
        st.warning("No student records found. Add students first!")
        return
    
    student_list = [f"{s['roll']} - {s['name']}" for s in all_students]
    selected = st.selectbox("Select Student", student_list)
    roll = selected.split(" - ")[0]
    
    student = students_col.find_one({"roll": roll}, {"_id": 0})
    subjects = student["subjects"]
    
    df = pd.DataFrame(subjects).T.reset_index()
    df.rename(columns={"index": "Subject"}, inplace=True)
    
    st.write("### Subject-wise Performance")
    st.dataframe(df)
    
    # Line chart CAT1 vs CAT2
    fig = px.line(df, x="Subject", y=["CAT1", "CAT2"], markers=True, title="CAT1 vs CAT2 Marks")
    st.plotly_chart(fig)
    
    # Attendance chart
    fig2 = px.bar(df, x="Subject", y="attendance", title="Attendance per Subject", text="attendance")
    st.plotly_chart(fig2)
    
    # Improvement suggestions & future prediction
    st.subheader("Performance Suggestions & Predictions")
    for idx, row in df.iterrows():
        predicted = 0.4*row["CAT2"] + 0.4*row["CAT1"] + 0.2*row["attendance"]
        suggestion = ""
        if row["attendance"] < 75:
            suggestion += f"⚠️ Improve attendance in {row['Subject']}. "
        if row["CAT2"] < row["CAT1"]:
            suggestion += f"Focus on {row['Subject']} topics for next exam. "
        if suggestion == "":
            suggestion = "👍 Good performance!"
        st.write(f"{row['Subject']}: Predicted next exam ~ {predicted:.1f} | {suggestion}")

# ------------------- Streamlit UI -------------------

st.title("🎓 Single-Student Detailed Performance Analyzer")

menu = st.sidebar.selectbox("Menu", ["Add/Update Student", "Analyze Student"])
if menu == "Add/Update Student":
    add_student_subject_data()
else:
    analyze_student()
