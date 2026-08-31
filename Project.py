import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import os
import hashlib
from model_train import train_linear_model
import numpy as np
# NEW: Import extended authentication module
import auth_extended
import time

st.set_page_config(page_title="Smart Expense Analyzer", layout="wide", page_icon="💰")

# ---------------- LOAD CSS ---------------- #
def load_css():
    with open("Style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ---------------- FILE SETUP ---------------- #
os.makedirs("dataset", exist_ok=True)
FILE = "smart_expense_dataset.csv"
USERS_FILE = "users.csv"

# ---------------- PASSWORD SECURITY ---------------- #
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    """Load users from file or return default users"""
    if os.path.exists(USERS_FILE):
        df_users = pd.read_csv(USERS_FILE)
        return dict(zip(df_users['username'], df_users['password_hash']))
    else:
        # Create default users file
        default_users = {
            "biguser": hash_password("1234"),
            "smalluser": hash_password("5678")
        }
        df_default = pd.DataFrame(list(default_users.items()), columns=['username', 'password_hash'])
        df_default.to_csv(USERS_FILE, index=False)
        return default_users

def save_user(username, password_hash):
    """Save new user to CSV file"""
    if os.path.exists(USERS_FILE):
        df_users = pd.read_csv(USERS_FILE)
    else:
        df_users = pd.DataFrame(columns=['username', 'password_hash'])
    
    # Check if user already exists
    if username in df_users['username'].values:
        return False
    
    # Add new user
    new_user = pd.DataFrame([[username, password_hash]], columns=['username', 'password_hash'])
    df_users = pd.concat([df_users, new_user], ignore_index=True)
    df_users.to_csv(USERS_FILE, index=False)
    return True

# Load users
USERS = load_users()

# ---------------- LOAD / SAVE DATA ---------------- #
def load_data():
    columns = ["Name","Type","Category","Amount","Date"]

    if os.path.exists(FILE):
        df = pd.read_csv(FILE)
    else:
        df = pd.DataFrame(columns=columns)
        df.to_csv(FILE, index=False)

    # ensure required columns exist
    for col in columns:
        if col not in df.columns:
            df[col] = None

    return df

def save_data(df):
    """Save data to CSV file"""
    df.to_csv(FILE, index=False)

# ---------------- SESSION STATE ---------------- #
if "login" not in st.session_state:
    st.session_state.login = False
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "show_reset_confirm" not in st.session_state:
    st.session_state.show_reset_confirm = False
# NEW: Add session state for forgot password
if "show_forgot_password" not in st.session_state:
    st.session_state.show_forgot_password = False
if "show_password_reset" not in st.session_state:
    st.session_state.show_password_reset = False

# ---- SECURITY SESSION VARIABLES ---- #
if "login_attempts" not in st.session_state:
    st.session_state.login_attempts = 0

if "lock_time" not in st.session_state:
    st.session_state.lock_time = None

if "last_activity" not in st.session_state:
    st.session_state.last_activity = datetime.now()

# ================= LOGIN/REGISTER PAGE ================= #
if not st.session_state.login:

    top_space1, center_col, top_space2 = st.columns([1.2, 1.6, 1.2])

    with center_col:
        st.markdown("""
            <div class="login-page-wrap">
                <div class="login-header-only">
                    <div class="login-icon">💵</div>
                    <div class="login-title">Smart Expense Analyzer</div>
                    <div class="login-subtitle">Track your money.Own your future.</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        
        # Add tabs for Login and Register
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
        
        # ===== LOGIN TAB ===== #
        with tab1:
            st.markdown('<p class="input-label">👤 Username</p>', unsafe_allow_html=True)
            login_username = st.text_input(
                "Login Username",
                placeholder="Enter your username",
                label_visibility="collapsed",
                key="login_user"
            )

            st.markdown('<p class="input-label">🔒 Password</p>', unsafe_allow_html=True)
            login_password = st.text_input(
                "Login Password",
                type="password",
                placeholder="Enter your password",
                label_visibility="collapsed",
                key="login_pass"
            )

            st.markdown("<br>", unsafe_allow_html=True)

            # NEW: Add Forgot Password link and check for lock
            if st.session_state.lock_time and (datetime.now() - st.session_state.lock_time).seconds < 60:
                st.error("🔒 Too many failed attempts. Try again after 1 minute.")
            else:
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Login", width="stretch", key="login_btn"):
                        # ✅ VALIDATION
                        if not login_username or not login_password:
                            st.error("❌ All fields are required!")

                        elif len(login_password) < 4:
                            st.error("❌ Password must be at least 4 characters!")

                        elif login_username not in USERS:
                            st.error("❌ Username does not exist!")

                        elif USERS[login_username] != hash_password(login_password):
                            st.session_state.login_attempts += 1
                            st.error(f"❌ Wrong password ({st.session_state.login_attempts}/3)")

                            if st.session_state.login_attempts >= 3:
                                st.session_state.lock_time = datetime.now()
                                st.session_state.login_attempts = 0
                                st.warning("🚫 Account locked for 1 minute!")

                        else:
                            # ✅ SUCCESS LOGIN
                            st.session_state.login = True
                            st.session_state.user = login_username
                            st.session_state.login_attempts = 0
                            st.success("✅ Login Approved")
                            st.rerun()
                
                with col2:
                    if st.button("🔑 Forgot Password?", width="stretch", key="forgot_pwd_link"):
                        st.session_state.show_forgot_password = True
                        st.rerun()
            
            # NEW: Show forgot password form if clicked
            if st.session_state.get('show_forgot_password', False):
                st.markdown("---")
                auth_extended.render_forgot_password()
                if st.button("← Back to Login", width="stretch", key="back_to_login"):
                    st.session_state.show_forgot_password = False
                    st.rerun()
        
        # ===== REGISTER TAB ===== #
        with tab2:
            st.markdown('<p class="input-label">👤 New Username</p>', unsafe_allow_html=True)
            reg_username = st.text_input(
                "Register Username",
                placeholder="Choose a username",
                label_visibility="collapsed",
                key="reg_user"
            )

            st.markdown('<p class="input-label">🔒 New Password</p>', unsafe_allow_html=True)
            reg_password = st.text_input(
                "Register Password",
                type="password",
                placeholder="Choose a password",
                label_visibility="collapsed",
                key="reg_pass"
            )

            st.markdown('<p class="input-label">🔒 Confirm Password</p>', unsafe_allow_html=True)
            reg_confirm = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Confirm your password",
                label_visibility="collapsed",
                key="reg_confirm"
            )

            st.markdown("<br>", unsafe_allow_html=True)

            if st.button("Register", width="stretch", key="register_btn"):
                if not reg_username or not reg_password:
                    st.error("❌ Username and password are required!")
                elif reg_password != reg_confirm:
                    st.error("❌ Passwords do not match!")
                elif reg_username in USERS:
                    st.error("❌ Username already exists!")
                else:
                    # Save new user
                    password_hash = hash_password(reg_password)
                    if save_user(reg_username, password_hash):
                        # Reload users dictionary
                        USERS[reg_username] = password_hash
                        st.success("✅ Registration successful! Please login.")
                    else:
                        st.error("❌ Registration failed. Please try again.")

        st.markdown('</div>', unsafe_allow_html=True)

    st.stop()

# ================= LOAD USER DATA ================= #
df = load_data()

# Filter data for current user only
if "Name" in df.columns:
    df = df[df["Name"] == st.session_state.user].copy()
else:
    df = pd.DataFrame(columns=["Name","Type","Category","Amount","Date"])

# Ensure Amount is numeric
if not df.empty and "Amount" in df.columns:
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)

username = st.session_state.user

# ================= NAVIGATION ================= #
pages     = ["📊 Dashboard", "🔮 Prediction", "🔔 Budget Alert", "⚙️ Settings"]
page_keys = ["Dashboard", "Prediction", "Budget Alert", "Settings"]

nav_cols = st.columns(len(pages))

for i, (label, key) in enumerate(zip(pages, page_keys)):
    with nav_cols[i]:
        is_active = st.session_state.page == key
        btn_class = "active-nav-btn" if is_active else "inactive-nav-btn"
        st.markdown(f'<div class="{btn_class}">', unsafe_allow_html=True)
        if st.button(label, width="stretch", key=f"nav_{key}"):
            st.session_state.page = key
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")

# ---------------- WELCOME BAR ---------------- #
col1, col2 = st.columns([6, 1])

col1.markdown(f"""
    <div class="welcome-bar">
        <div class="welcome-left">
            <span class="welcome-icon">👋</span>
            <div>
                <p class="welcome-name">Welcome back, <strong>{username}</strong></p>
                <p class="welcome-sub">Here's your financial summary</p>
            </div>
        </div>
        <span class="welcome-badge">🟢 Active</span>
    </div>
""", unsafe_allow_html=True)

if col2.button("🚪 Logout", key="logout_btn"):
    st.session_state.clear()
    st.rerun()

st.markdown("---")

page = st.session_state.page

# ================= DASHBOARD ================= #
if page == "Dashboard":

    if not df.empty:
        income  = df[df["Type"] == "Income"]["Amount"].sum()
        expense = df[df["Type"] == "Expense"]["Amount"].sum()
    else:
        income = expense = 0
    balance = income - expense

    # ---- KPI CARDS ---- #
    st.markdown('<p class="section-title">💼 Financial Overview</p>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(f"""
            <div class="kpi-card kpi-green">
                <div class="kpi-icon">💚</div>
                <div class="kpi-label">Total Income</div>
                <div class="kpi-value">₹ {income:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
            <div class="kpi-card kpi-red">
                <div class="kpi-icon">🔴</div>
                <div class="kpi-label">Total Expense</div>
                <div class="kpi-value">₹ {expense:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    with c3:
        bal_color = "kpi-blue" if balance >= 0 else "kpi-red"
        st.markdown(f"""
            <div class="kpi-card {bal_color}">
                <div class="kpi-icon">💰</div>
                <div class="kpi-label">Net Balance</div>
                <div class="kpi-value">₹ {balance:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ---- ADD TRANSACTION FORM ---- #
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    st.markdown('<p class="section-title">➕ Add New Transaction</p>', unsafe_allow_html=True)

    income_categories  = ["Salary", "Bonus", "Investment", "Others"]
    expense_categories = ["Bills", "Food", "Shopping", "Transport", "Entertainment", "Others"]

    fc1, fc2 = st.columns(2)
    with fc1:
        t_type = st.selectbox("Transaction Type", ["Income", "Expense"], key="dashboard_type")
    with fc2:
        if t_type == "Income":
            category = st.selectbox("Category", income_categories, key="dashboard_income_cat")
        else:
            category = st.selectbox("Category", expense_categories, key="dashboard_expense_cat")

    fa1, fa2 = st.columns(2)
    with fa1:
        amount = st.number_input("Amount (₹)", min_value=0.0, key="dashboard_amount")
    with fa2:
        date = st.date_input("Date", datetime.today(), key="dashboard_date")

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("✅  Add Transaction", width="stretch", key="dashboard_add"):
        new = {
            "Name": username, 
            "Type": t_type,
            "Category": category, 
            "Amount": amount, 
            "Date": str(date)
        }
        # Load full dataset, add transaction, save
        full_df = load_data()
        full_df = pd.concat([full_df, pd.DataFrame([new])], ignore_index=True)
        save_data(full_df)
        st.success("✅ Transaction Added Successfully!")
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # ---- CHARTS (Improved) ---- #
    if not df.empty and len(df) > 0:

        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date"])
        df["Month"] = df["Date"].dt.to_period("M")
        df["Month_Str"] = df["Month"].astype(str)
        df["Day"] = df["Date"].dt.day
        df["Weekday"] = df["Date"].dt.day_name()

        # Monthly trend
        monthly = df.groupby(["Month_Str", "Type"])["Amount"].sum().reset_index()
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="section-title">📈 Advanced Spending Analytics</p>', unsafe_allow_html=True)

        # Create tabs for different charts
        chart_tab1, chart_tab2, chart_tab3 = st.tabs(["🥧 Category Distribution", "📊 Income vs Expense", "📈 Daily Pattern"])

        with chart_tab1:
            # Improved pie chart with better formatting
            cat_expense = df[df["Type"] == "Expense"].groupby("Category")["Amount"].sum().reset_index()
            if not cat_expense.empty:
                fig1 = px.pie(
                    cat_expense, names="Category", values="Amount",
                    title="🍩 Expense Distribution by Category", 
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig1.update_layout(
                    paper_bgcolor="white",
                    font=dict(family="Segoe UI", size=13),
                    title_font=dict(size=16, color="#1f2937"),
                    margin=dict(t=50, b=10)
                )
                fig1.update_traces(
                    textposition="inside", 
                    textinfo="percent+label",
                    hovertemplate="<b>%{label}</b><br>Amount: ₹%{value:,.2f}<br>Percentage: %{percent}<extra></extra>"
                )
                st.plotly_chart(fig1, width="stretch")
            else:
                st.info("No expense data available for category distribution")

        with chart_tab2:
            # Income vs Expense bar chart
            monthly_ie = df.groupby(["Month_Str", "Type"])["Amount"].sum().reset_index()
            if not monthly_ie.empty:
                fig2 = px.bar(
                    monthly_ie, x="Month_Str", y="Amount", color="Type",
                    barmode="group", title="📊 Monthly Income vs Expense",
                    color_discrete_map={"Income": "#16a34a", "Expense": "#dc2626"},
                    text_auto='.2s'
                )
                fig2.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    font=dict(family="Segoe UI", size=13),
                    title_font=dict(size=16, color="#1f2937"),
                    xaxis=dict(showgrid=False, title="Month", tickangle=45),
                    yaxis=dict(gridcolor="#f3f4f6", title="Amount (₹)"),
                    legend_title_text="",
                    margin=dict(t=50, b=80)
                )
                st.plotly_chart(fig2, width="stretch")
            else:
                st.info("No data for income vs expense chart")

        with chart_tab3:
            # Daily spending pattern (last 30 days)
            last_30_days = df[df["Date"] >= df["Date"].max() - pd.Timedelta(days=30)]
            if not last_30_days.empty:
                daily = last_30_days.groupby("Date")["Amount"].sum().reset_index()
                fig3 = px.bar(
                    daily, x="Date", y="Amount",
                    title="📈 Daily Spending (Last 30 Days)",
                    color_discrete_sequence=["#f59e0b"]
                )
                fig3.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    font=dict(family="Segoe UI", size=13),
                    title_font=dict(size=16, color="#1f2937"),
                    xaxis=dict(showgrid=False, title="Date"),
                    yaxis=dict(gridcolor="#f3f4f6", title="Amount (₹)"),
                    margin=dict(t=50, b=50)
                )
                st.plotly_chart(fig3, width="stretch")
                
                # Add weekday analysis
                df['Weekday'] = df['Date'].dt.day_name()
                weekday_avg = df[df['Type'] == 'Expense'].groupby('Weekday')['Amount'].mean().reindex(
                    ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                ).reset_index()
                
                fig5 = px.line(
                    weekday_avg, x="Weekday", y="Amount",
                    title="📊 Average Spending by Day of Week",
                    markers=True,
                    color_discrete_sequence=["#8b5cf6"]
                )
                fig5.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    font=dict(family="Segoe UI", size=13),
                    title_font=dict(size=16, color="#1f2937"),
                    xaxis=dict(showgrid=False, title=""),
                    yaxis=dict(gridcolor="#f3f4f6", title="Avg Amount (₹)"),
                    margin=dict(t=50, b=30)
                )
                st.plotly_chart(fig5, width="stretch")
            else:
                st.info("No data available for daily pattern analysis")

        # ---- RECENT TRANSACTIONS ---- #
        st.markdown('<p class="section-title">🧾 Recent Transactions</p>', unsafe_allow_html=True)
        recent = df.sort_values("Date", ascending=False).head(10).copy()
        if not recent.empty:
            recent["Date"]   = recent["Date"].dt.strftime("%d %b %Y")
            recent["Amount"] = recent["Amount"].apply(lambda x: f"₹ {x:,.2f}")
            st.dataframe(
                recent[["Date", "Type", "Category", "Amount"]],
                width="stretch", 
                hide_index=True
            )
        else:
            st.info("No transactions yet. Add your first transaction above!")

    else:
        st.info("👆 Start by adding your first transaction using the form above!")

# ================= PREDICTION ================= #
elif page == "Prediction":

    st.markdown('<p class="section-title">🔮 Expense Prediction</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Linear regression trained on your monthly spending history.</p>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    if not df.empty and len(df) > 0:

        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date"])
        df["Month"] = df["Date"].dt.to_period("M")
        
        # Calculate monthly expenses (only Expense type for prediction)
        monthly_expense = df[df["Type"] == "Expense"].groupby("Month")["Amount"].sum().reset_index()
        
        if len(monthly_expense) >= 3:  # Need at least 3 months for meaningful prediction

            monthly_expense["Index"] = range(len(monthly_expense))
            monthly_expense["Month_Str"] = monthly_expense["Month"].astype(str)

            X = monthly_expense[["Index"]]
            y = monthly_expense["Amount"]

            # model = LinearRegression()
            # model.fit(X, y)

            # next_month  = [[len(monthly_expense)]]
            # prediction  = model.predict(next_month)[0]
            # y_pred      = model.predict(X)
            # r2          = r2_score(y, y_pred)
            # mae         = mean_absolute_error(y, y_pred)

            from model_train import train_linear_model

            model, prediction, y_pred, r2, mae = train_linear_model(monthly_expense)

            monthly_expense["Predicted"] = y_pred

            # Create prediction chart
            fig = px.line(
                monthly_expense, x="Month_Str", y=["Amount", "Predicted"],
                markers=True, title="📈 Actual vs Predicted Monthly Expense Trend",
                color_discrete_map={"Amount": "#2563eb", "Predicted": "#f59e0b"}
            )
            fig.update_layout(
                plot_bgcolor="white", paper_bgcolor="white",
                font=dict(family="Segoe UI", size=13),
                title_font=dict(size=16, color="#1f2937"),
                legend_title_text="",
                xaxis=dict(showgrid=False, title="Month", tickangle=45),
                yaxis=dict(gridcolor="#f3f4f6", title="Amount (₹)"),
                margin=dict(t=50, b=80)
            )
            fig.update_traces(line=dict(width=3), marker=dict(size=8))
            st.plotly_chart(fig, width="stretch")

            # Add trend analysis
            trend = "increasing" if model.coef_[0] > 0 else "decreasing"
            trend_color = "#dc2626" if trend == "increasing" else "#16a34a"
            
            st.markdown(f"""
                <div class="info-box" style="margin-bottom: 20px;">
                    📊 <strong>Trend Analysis:</strong> Your expenses are <span style="color:{trend_color}; font-weight:bold">{trend}</span> 
                    by approximately <strong>₹ {abs(model.coef_[0]):,.0f}</strong> per month on average.
                </div>
            """, unsafe_allow_html=True)

            # ---- METRIC CARDS ---- #
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.markdown(f"""
                    <div class="kpi-card kpi-blue">
                        <div class="kpi-icon">🔮</div>
                        <div class="kpi-label">Predicted Next Month</div>
                        <div class="kpi-value">₹ {max(0, round(prediction, 2)):,.0f}</div>
                    </div>
                """, unsafe_allow_html=True)

            with col2:
                avg_expense = monthly_expense["Amount"].mean()
                st.markdown(f"""
                    <div class="kpi-card kpi-green">
                        <div class="kpi-icon">📊</div>
                        <div class="kpi-label">Average Monthly</div>
                        <div class="kpi-value">₹ {avg_expense:,.0f}</div>
                    </div>
                """, unsafe_allow_html=True)

            with col3:
                r2_color = "kpi-green" if r2 >= 0.7 else ("kpi-orange" if r2 >= 0.4 else "kpi-red")
                st.markdown(f"""
                    <div class="kpi-card {r2_color}">
                        <div class="kpi-icon">📐</div>
                        <div class="kpi-label">Model Accuracy (R²)</div>
                        <div class="kpi-value">{r2*100:.1f}%</div>
                    </div>
                """, unsafe_allow_html=True)

            with col4:
                st.markdown(f"""
                    <div class="kpi-card kpi-orange">
                        <div class="kpi-icon">📉</div>
                        <div class="kpi-label">Avg Error (MAE)</div>
                        <div class="kpi-value">₹ {mae:,.0f}</div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            
            # Confidence level based on R²
            confidence = "High" if r2 >= 0.7 else ("Medium" if r2 >= 0.4 else "Low")
            confidence_color = "#16a34a" if confidence == "High" else ("#f59e0b" if confidence == "Medium" else "#dc2626")
            
            st.markdown(f"""
                <div class="info-box">
                    💡 <strong>Prediction Insight:</strong> Based on your {len(monthly_expense)} months of spending history, 
                    your estimated expense for next month is <strong>₹ {max(0, round(prediction, 2)):,.0f}</strong>.<br>
                    📈 The model explains <strong>{r2*100:.1f}%</strong> of the variance in your data 
                    (<span style="color:{confidence_color}; font-weight:bold">{confidence} confidence</span>).
                </div>
            """, unsafe_allow_html=True)

        else:
            st.warning(f"⚠️ Need at least 3 months of expense data to generate predictions. You currently have {len(monthly_expense)} month(s).")

    else:
        st.info("ℹ️ No transaction data found. Please add transactions on the Dashboard first.")

# ================= BUDGET ALERT ================= #
elif page == "Budget Alert":

    st.markdown('<p class="section-title">🔔 Budget Alert</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Set a monthly budget limit and monitor your spending status.</p>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<div class="form-card">', unsafe_allow_html=True)

    # Calculate current month's expense
    current_month = datetime.now().strftime("%Y-%m")
    if not df.empty and "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        current_month_expense = df[
            (df["Type"] == "Expense") & 
            (df["Date"].dt.strftime("%Y-%m") == current_month)
        ]["Amount"].sum()
    else:
        current_month_expense = 0

    st.markdown(f"""
        <div class="budget-current">
            <span>💸 Current Month's Expense:</span>
            <strong>₹ {current_month_expense:,.2f}</strong>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Initialize budget in session state
    if "monthly_budget" not in st.session_state:
        st.session_state.monthly_budget = 0.0

    budget = st.number_input(
        "💵 Set Monthly Budget (₹)", 
        min_value=0.0, 
        value=st.session_state.monthly_budget,
        key="budget_input"
    )
    st.session_state.monthly_budget = budget

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        check_btn = st.button("🔍 Check Budget Status", width="stretch", key="check_budget")
    with col2:
        if st.button("🔄 Reset Budget", width="stretch", key="reset_budget"):
            st.session_state.monthly_budget = 0.0
            st.rerun()

    if check_btn or (budget > 0 and st.session_state.get("budget_checked", False)):
        st.session_state.budget_checked = True
        
        if budget > 0:
            used_pct = min(current_month_expense / budget, 1.0) if budget > 0 else 0
            
            # Determine status and color
            if used_pct < 0.75:
                bar_color = "#16a34a"
                status = "🟢 Safe"
                status_text = "You're doing great! Keep it up."
            elif used_pct < 1.0:
                bar_color = "#f59e0b"
                status = "🟡 Warning"
                status_text = "You're approaching your budget limit."
            else:
                bar_color = "#dc2626"
                status = "🔴 Exceeded"
                status_text = "You've exceeded your budget!"

            # Progress bar
            st.markdown(f"""
                <div class="budget-progress-wrap">
                    <div style="display:flex; justify-content:space-between; font-size:14px;
                                color:#374151; margin-bottom:8px; font-weight:600;">
                        <span>Spent: ₹ {current_month_expense:,.2f}</span>
                        <span>Budget: ₹ {budget:,.2f}</span>
                    </div>
                    <div class="progress-bar-bg">
                        <div class="progress-bar-fill"
                             style="width:{used_pct*100:.1f}%; background:{bar_color};">
                        </div>
                    </div>
                    <div style="display:flex; justify-content:space-between;
                                margin-top:6px; font-size:13px; color:#6b7280;">
                        <span>{status} - {status_text}</span>
                        <span>{used_pct*100:.1f}% used</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Detailed analysis
            if current_month_expense > budget:
                over = current_month_expense - budget
                st.error(f"🚨 Budget Exceeded by ₹ {over:,.2f}! Consider reviewing your spending habits.")
                
                # Suggest categories to reduce
                if not df.empty:
                    current_month_cats = df[
                        (df["Type"] == "Expense") & 
                        (df["Date"].dt.strftime("%Y-%m") == current_month)
                    ].groupby("Category")["Amount"].sum().sort_values(ascending=False)
                    
                    if not current_month_cats.empty:
                        st.markdown("#### Top Spending Categories This Month:")
                        for cat, amt in current_month_cats.head(3).items():
                            st.markdown(f"- **{cat}**: ₹ {amt:,.2f}")
            else:
                remaining = budget - current_month_expense
                days_left = (datetime.now().replace(day=1, month=datetime.now().month % 12 + 1) - datetime.now()).days
                daily_budget = remaining / max(days_left, 1)
                
                st.success(f"✅ You're within budget! ₹ {remaining:,.2f} remaining.")
                st.markdown(f"📅 {days_left} days left in month → **₹ {daily_budget:,.0f}/day** recommended spending")

        else:
            st.warning("⚠️ Please enter a valid budget amount.")

    st.markdown('</div>', unsafe_allow_html=True)

    # ---- CATEGORY EXPENSE BREAKDOWN ---- #
    if not df.empty and len(df[df["Type"] == "Expense"]) > 0:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="section-title">📂 Expense Breakdown by Category</p>', unsafe_allow_html=True)

        # Current month vs average comparison
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### This Month's Expenses")
            current_month_cats = df[
                (df["Type"] == "Expense") & 
                (df["Date"].dt.strftime("%Y-%m") == current_month)
            ].groupby("Category")["Amount"].sum().reset_index()
            
            if not current_month_cats.empty:
                fig1 = px.pie(
                    current_month_cats, 
                    values="Amount", 
                    names="Category",
                    title="Current Month Distribution",
                    hole=0.4
                )
                fig1.update_layout(margin=dict(t=30, b=0))
                st.plotly_chart(fig1, width="stretch")
            else:
                st.info("No expenses this month")
        
        with col2:
            st.markdown("##### Average Monthly Expenses")
            avg_monthly_cats = df[df["Type"] == "Expense"].groupby("Category")["Amount"].mean().reset_index()
            fig2 = px.bar(
                avg_monthly_cats.sort_values("Amount", ascending=True),
                x="Amount", y="Category",
                orientation="h",
                title="Average Monthly by Category",
                color="Amount",
                color_continuous_scale=["#bfdbfe", "#2563eb"]
            )
            fig2.update_layout(
                xaxis_title="Avg Amount (₹)",
                yaxis_title="",
                coloraxis_showscale=False,
                margin=dict(t=30, b=30)
            )
            st.plotly_chart(fig2, width="stretch")

# ================= SETTINGS ================= #
elif page == "Settings":

    st.markdown('<p class="section-title">⚙️ Application Settings</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Manage your account, export data, and configure preferences.</p>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # ---- ACCOUNT INFO ---- #
    if not df.empty and "Amount" in df.columns:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
        
        total_tx     = len(df)
        income  = df[df["Type"] == "Income"]["Amount"].sum() if "Type" in df.columns else 0
        expense = df[df["Type"] == "Expense"]["Amount"].sum() if "Type" in df.columns else 0
        net_balance  = income - expense
    else:
        total_tx = income = expense = net_balance = 0

    st.markdown('<p class="section-title">👤 Account Information</p>', unsafe_allow_html=True)
    st.markdown('<div class="form-card">', unsafe_allow_html=True)

    ai1, ai2, ai3, ai4 = st.columns(4)

    with ai1:
        st.markdown(f"""
            <div class="kpi-card kpi-blue">
                <div class="kpi-icon">👤</div>
                <div class="kpi-label">Username</div>
                <div class="kpi-value" style="font-size:20px;">{username}</div>
            </div>
        """, unsafe_allow_html=True)

    with ai2:
        st.markdown(f"""
            <div class="kpi-card kpi-orange">
                <div class="kpi-icon">📋</div>
                <div class="kpi-label">Total Transactions</div>
                <div class="kpi-value">{total_tx}</div>
            </div>
        """, unsafe_allow_html=True)

    with ai3:
        st.markdown(f"""
            <div class="kpi-card kpi-green">
                <div class="kpi-icon">💚</div>
                <div class="kpi-label">Total Income</div>
                <div class="kpi-value">₹ {income:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)

    with ai4:
        bal_cls = "kpi-blue" if net_balance >= 0 else "kpi-red"
        st.markdown(f"""
            <div class="kpi-card {bal_cls}">
                <div class="kpi-icon">💰</div>
                <div class="kpi-label">Net Balance</div>
                <div class="kpi-value">₹ {net_balance:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # NEW: Mobile Verification Section
    st.markdown("---")
    st.markdown('<p class="section-title">📱 Mobile Verification</p>', unsafe_allow_html=True)
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    auth_extended.render_mobile_verification()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p class="section-title">🔐 Password Reset</p>', unsafe_allow_html=True)
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    
    # Add password reset button
    if st.button("🔄 Change Password", width="stretch", key="show_password_reset"):
        st.session_state.show_password_reset = True
    
    if st.session_state.get('show_password_reset', False):
        auth_extended.render_password_reset()
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("---")

    # ---- EXPORT + RESET ---- #
    s1, s2 = st.columns(2)

    with s1:
        st.markdown('<div class="form-card">', unsafe_allow_html=True)
        st.markdown("#### 📥 Export Data")
        st.markdown('<p class="page-subtitle">Download all your transactions as an Excel file.</p>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("📊  Generate Excel File", width="stretch", key="generate_excel"):
            if not df.empty:
                # Create a copy with formatted columns for export
                export_df = df.copy()
                if "Date" in export_df.columns:
                    export_df["Date"] = pd.to_datetime(export_df["Date"]).dt.strftime("%Y-%m-%d")
                
                # Save to Excel
                file_name = f"{username}_expenses_{datetime.now().strftime('%Y%m%d')}.xlsx"
                export_df.to_excel(file_name, index=False)
                
                with open(file_name, "rb") as f:
                    st.download_button(
                        "⬇️ Click to Download",
                        data=f,
                        file_name=file_name,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        width="stretch"
                    )
            else:
                st.warning("No data to export!")

        st.markdown('</div>', unsafe_allow_html=True)

    with s2:
        st.markdown('<div class="form-card">', unsafe_allow_html=True)
        st.markdown("#### 🗑️ Reset Data")
        st.markdown('<p class="page-subtitle">Permanently delete all your transaction records.</p>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("⚠️  Reset All Data", width="stretch", key="reset_trigger"):
            st.session_state.show_reset_confirm = True

        if st.session_state.show_reset_confirm:
            st.warning("⚠️ This will permanently delete ALL your transactions. Are you sure?")
            col_yes, col_no = st.columns(2)

            with col_yes:
                if st.button("✅ Yes, Delete", width="stretch", key="confirm_reset"):
                    # Load full dataset
                    full_df = load_data()
                    # Remove current user's data
                    full_df = full_df[full_df["Name"] != username]
                    # Save back
                    save_data(full_df)
                    st.session_state.show_reset_confirm = False
                    st.session_state.reset_success = True
                    st.rerun()

            with col_no:
                if st.button("❌ Cancel", width="stretch", key="cancel_reset"):
                    st.session_state.show_reset_confirm = False
                    st.rerun()

        if st.session_state.get("reset_success", False):
            st.success("✅ All Data Reset Successfully!")
            st.session_state.reset_success = False

        st.markdown('</div>', unsafe_allow_html=True)
    
    # ---- DATA STATISTICS ---- #
    if not df.empty:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="section-title">📊 Data Statistics</p>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### Transaction Summary")
            summary = pd.DataFrame({
                "Metric": ["Total Transactions", "Total Income", "Total Expense", "Net Balance", "Avg Transaction"],
                "Value": [
                    f"{total_tx}",
                    f"₹ {income:,.2f}",
                    f"₹ {expense:,.2f}",
                    f"₹ {net_balance:,.2f}",
                    f"₹ {df['Amount'].mean():,.2f}" if total_tx > 0 else "₹ 0"
                ]
            })
            st.dataframe(summary, hide_index=True, width="stretch")
        
        with col2:
            if total_tx > 0:
                st.markdown("##### Category Breakdown")
                cat_summary = df.groupby("Category").agg({
                    "Amount": ["count", "sum", "mean"]
                }).round(2)
                cat_summary.columns = ["Count", "Total (₹)", "Average (₹)"]
                st.dataframe(cat_summary, width="stretch")