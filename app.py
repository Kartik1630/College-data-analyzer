import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Set page configuration
st.set_page_config(page_title="College Result Analysis", layout="wide")

# Title and Description
st.title("🎓 College Result Analysis System")
st.markdown("Analyze student performance, calculate averages, and identify toppers.")

# Load Data
@st.cache_data
def load_data(file):
    return pd.read_csv(file)

# Sidebar for File Upload
st.sidebar.header("Upload Data")
uploaded_file = st.sidebar.file_uploader("Upload your CSV file", type=["csv"])

# Use dummy data if no file is uploaded
if uploaded_file is not None:
    df = load_data(uploaded_file)
    st.sidebar.success("File uploaded successfully!")
else:
    st.sidebar.info("Using dummy data. Upload a CSV to analyze your own files.")
    try:
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_dir, "student_results.csv")
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        st.error("Dummy data file not found. Please upload a CSV.")
        st.stop()

# Main Dashboard
if not df.empty:
    # ------------------- Data Overview -------------------
    st.subheader("📋 Student Data Overview")
    st.dataframe(df.head())

    # ------------------- Analysis Logic -------------------
    # Assuming standard columns: 'Student Name', 'Roll Number', 'Subject', 'Marks', 'Total Marks'
    # Check if necessary columns exist
    required_columns = ['Student Name', 'Marks', 'Subject', 'Total Marks']
    if not all(col in df.columns for col in required_columns):
        st.error(f"The CSV file must contain the following columns: {', '.join(required_columns)}")
    else:
        # Calculate Percentage per student (aggregating subjects)
        student_agg = df.groupby(['Student Name', 'Roll Number']).agg({
            'Marks': 'sum',
            'Total Marks': 'sum'
        }).reset_index()
        student_agg['Percentage'] = (student_agg['Marks'] / student_agg['Total Marks']) * 100

        # Metrics
        total_students = len(student_agg)
        pass_mark = 40  # Standard pass mark
        # Student passes if their AVERAGE percentage is above 40 (Simple logic, can be refined to per-subject pass)
        passed_students = student_agg[student_agg['Percentage'] >= pass_mark]
        pass_percentage = (len(passed_students) / total_students) * 100
        
        avg_class_score = student_agg['Percentage'].mean()

        # ------------------- KPI Cards -------------------
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Students", total_students)
        col2.metric("Pass Percentage", f"{pass_percentage:.2f}%")
        col3.metric("Class Average", f"{avg_class_score:.2f}%")

        # ------------------- Toppers -------------------
        st.markdown("---")
        col_topper, col_chart = st.columns([1, 2])

        with col_topper:
            st.subheader("🏆 Top 3 Students")
            top_students = student_agg.sort_values(by='Percentage', ascending=False).head(3)
            st.table(top_students[['Student Name', 'Percentage']].style.format({"Percentage": "{:.2f}%"}))

        # ------------------- Visualizations -------------------
        with col_chart:
            st.subheader("📊 Subject-wise Average Marks")
            subject_avg = df.groupby('Subject')['Marks'].mean().sort_values()
            
            fig, ax = plt.subplots()
            subject_avg.plot(kind='barh', ax=ax, color='skyblue')
            ax.set_xlabel("Average Marks")
            ax.set_title("Average Performance by Subject")
            st.pyplot(fig)

        # ------------------- Detailed Analysis -------------------
        with st.expander("See Detailed Student Performance"):
            st.dataframe(student_agg.style.format({"Percentage": "{:.2f}%"}))

else:
    st.warning("No data available to analyze.")
