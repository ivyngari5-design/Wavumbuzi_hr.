import streamlit as st
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
import matplotlib.pyplot as plt
from datetime import datetime
import os

# ===== 1. PAGE CONFIG =====
st.set_page_config(page_title="Wavumbuzi HR System", layout="wide", page_icon="💼")

# ===== 2. CUSTOM CSS (Dark Navy & Blue Theme) =====
st.markdown("""
<style>
    .stApp { background-color: #0A1F44; color: white; }
    [data-testid="stSidebar"] { background-color: #051226; }
    .stButton>button { background-color: #1E90FF; color: white; border-radius: 8px; border: none; width: 100%; height: 3em; font-weight: bold; }
    .stTextInput>div>div>input { background-color: #162B4E; color: white; border: 1px solid #1E90FF; }
    h1, h2, h3 { color: #1E90FF; }
    .stDataFrame { background-color: white; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

# ===== 3. PERSISTENT HISTORY SETUP =====
HISTORY_FILE = "wavumbuzi_history.csv"

def save_to_history(data_dict):
    df = pd.DataFrame([data_dict])
    if not os.path.isfile(HISTORY_FILE):
        df.to_csv(HISTORY_FILE, index=False)
    else:
        df.to_csv(HISTORY_FILE, mode='a', header=False, index=False)

# Session State for Login
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ===== 4. LOGIN PAGE =====
def login_page():
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        # LOOKING FOR: login_cover.jpg
        if os.path.exists("login_cover.jpg"):
            st.image("login_cover.jpg", use_container_width=True)
        else:
            st.warning("📸 Please save an image as 'login_cover.jpg' in your folder.")
            st.info("Using fallback image...")
            st.image("https://unsplash.com", use_container_width=True)

    with col2:
        st.write("## 🔐 Wavumbuzi HR Portal")
        st.write("Identify talent risks with AI-driven analytics.")
        
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        
        if st.button("Log In"):
            if username == "admin" and password == "1234":
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Invalid credentials. Try admin / 1234")

# ===== 5. MAIN APPLICATION =====
def main_app():
    # Sidebar
    st.sidebar.title("💼 Wavumbuzi HR")
    page = st.sidebar.radio("Navigation", ["Home Dashboard", "Run Prediction", "Past History"])
    
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # Load Data & Model
    try:
        data = pd.read_csv("HR.csv")
        data['Attrition'] = data['Attrition'].map({'Yes': 1, 'No': 0})
        data['Job_Code'] = data['JobRole'].astype('category').cat.codes
        
        X = data[['Age', 'MonthlyIncome', 'YearsAtCompany', 'Job_Code', 'PerformanceRating']]
        y = data['Attrition']
        model = DecisionTreeClassifier().fit(X, y)
    except:
        st.error("❌ Error: 'HR.csv' not found. Please upload the dataset to the folder.")
        return

    # --- HOME PAGE ---
    if page == "Home Dashboard":
        st.title("📈 Workforce Intelligence Dashboard")
        
        # LOOKING FOR: home_banner.jpg
        if os.path.exists("home_banner.jpg"):
            st.image("home_banner.jpg", use_container_width=True)
        else:
            st.image("https://unsplash.com", use_container_width=True)
            
        st.write("### Welcome to Wavumbuzi HR Analytics")
        st.markdown("""
        This tool uses Machine Learning to monitor:
        - **Attrition Risk:** Predict which employees are likely to leave.
        - **Performance Trends:** Identify high-performing talent.
        - **Compensation Analysis:** Compare salary vs. tenure.
        """)

    # --- PREDICTION TOOL ---
    elif page == "Run Prediction":
        st.title("🔍 New Employee Risk Analysis")
        
        with st.container():
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Full Name")
                age = st.slider("Age", 18, 65, 30)
                role = st.selectbox("Role", ["Manager", "Engineer", "Sales", "HR", "Technician"])
            with c2:
                income = st.number_input("Monthly Salary (Ksh)", value=45000)
                years = st.slider("Years at Company", 0, 40, 5)
                perf = st.slider("Performance Rating (1-5)", 1, 5, 3)

        role_map = {"Manager": 0, "Engineer": 1, "Sales": 2, "HR": 3, "Technician": 4}

        if st.button("Run AI Analysis"):
            if not name:
                st.warning("Please enter employee name.")
            else:
                pred = model.predict([[age, income, years, role_map[role], perf]])
                status = "High Risk" if pred == 1 else "Low Risk"
                score = int((5 - perf) * 10 + (40 - years) * 0.5)
                
                # Save to Persistent History
                save_to_history({
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Employee": name,
                    "Position": role,
                    "Result": status,
                    "Risk Score": f"{score}%"
                })
                
                st.divider()
                if pred == 1:
                    st.error(f"### 🚩 RESULT: {name} is at {status}")
                else:
                    st.success(f"### ✅ RESULT: {name} is at {status}")
                
                st.info(f"The system calculated a risk score of {score}% based on current patterns.")

    # --- PAST HISTORY PAGE ---
    elif page == "Past History":
        st.title("📜 Past Prediction Records")
        st.write("Review all previous talent risk assessments below.")
        
        if os.path.exists(HISTORY_FILE):
            history_df = pd.read_csv(HISTORY_FILE)
            st.dataframe(history_df, use_container_width=True)
            
            # Action Buttons
            c1, c2 = st.columns(2)
            with c1:
                csv = history_df.to_csv(index=False).encode('utf-8')
                st.download_button("📥 Export History to CSV", data=csv, file_name="Wavumbuzi_HR_Report.csv")
            with c2:
                if st.button("🗑️ Wipe All Records"):
                    os.remove(HISTORY_FILE)
                    st.success("History cleared.")
                    st.rerun()
        else:
            st.info("No assessment records found. Run a prediction to start building your log.")

# ===== 6. RUN LOGIC =====
if not st.session_state.logged_in:
    login_page()
else:
    main_app()
