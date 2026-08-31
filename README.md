# 💎 Smart Expense Analyzer & Budget Prediction

[![Python Version](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=Plotly&logoColor=white)](https://plotly.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Status](https://img.shields.io/badge/Status-Active%20%2F%20Production%20Ready-brightgreen?style=for-the-badge)]()

> An intelligent, full-stack personal finance management and machine learning-driven budget prediction platform designed to track real-time transactions, monitor cash flow health, analyze historical spending behaviors, and forecast future expenditure trends with mathematical precision.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [System Architecture & Tech Stack](#-system-architecture--tech-stack)
- [Data Science & ML Pipeline](#-data-science--ml-pipeline)
- [Repository Structure](#-repository-structure)
- [Installation & Setup](#-installation--setup)
- [Running the Application](#-running-the-application)
- [Default Demo Credentials](#-default-demo-credentials)
- [Module Deep Dive](#-module-deep-dive)
- [Project Timeline & Gantt Chart](#-project-timeline--gantt-chart)
- [License & Acknowledgments](#-license--acknowledgments)

---

## 🌟 Overview

**Smart Expense Analyzer and Budget Prediction** is a data science and machine learning web application built to empower users with actionable financial intelligence. Beyond traditional ledger tracking, the platform integrates predictive linear modeling, real-time threshold alert algorithms, interactive Plotly visualizations, and enterprise-grade multi-user authentication.

Whether planning personal monthly budgets or analyzing multi-month spending velocity, the application provides instantaneous feedback, trend momentum analysis, and automated daily allowance recommendations.

---

## 🚀 Key Features

### 1. 📊 Interactive Financial Dashboard
- **Real-Time KPI Metric Cards**: High-contrast indicators for **Total Inflow (Income)**, **Total Outflow (Expenses)**, **Net Balance (Surplus/Deficit)**, and **Savings Rate %**.
- **Lightning-Fast Transaction Entry**: Record daily revenues and expenditures categorized under Food, Bills, Shopping, Transport, Entertainment, Healthcare, Freelance, Salary, and more.
- **Dynamic Plotly Visualizations**:
  - 🍩 **Category Breakdown Donut Chart**: Proportional expense distribution with percentage breakdowns and top spending drivers.
  - 📊 **Monthly Inflow vs. Outflow Grouped Bar Chart**: Month-over-month cash flow health comparison.
  - 📈 **30-Day Daily Burn & Weekday Spending Patterns**: Identify peak spending days (e.g., weekends vs. weekdays) and monthly spending velocity.
- **Recent Activity Ledger**: Tabular history with color-coded transaction badges and date stamps.

### 2. 🔮 Machine Learning Expenditure Forecasting
- **Linear Regression Predictive Engine**: Analyzes multi-month historical expenditure to project obligations for upcoming billing cycles.
- **Model Evaluation Metrics**: Real-time computation of **$R^2$ Score (Accuracy / Confidence)** and **MAE (Mean Absolute Error)**.
- **Trend Velocity & Direction Analysis**: Identifies if spending velocity is increasing or decreasing along with the average monthly slope ($\Delta \text{₹}/\text{month}$).
- **AI Financial Advisory Summary**: Generates actionable safety reserve recommendations ($Prediction + MAE$) to prevent shortfalls.

### 3. 🔔 Intelligent Budget Alerts & Tracking
- **Configurable Spending Limits**: User-defined monthly expenditure caps with quick one-click presets (**₹15k**, **₹25k**, **₹50k**).
- **Dynamic Multi-State Health Monitor**:
  - 🟢 **Safe (< 75%)**: Well within allocated budget.
  - 🟡 **Warning (75% – 100%)**: Nearing threshold limit.
  - 🔴 **Exceeded (> 100%)**: Critical budget overrun with excess amount flagged.
- **Smart Burn-Rate Recommendation**: Calculates exact days remaining in the month and dynamically suggests a maximum allowable **Daily Burn Rate (₹/day)**.
- **Category-Wise Monthly Breakdown**: Interactive bar chart displaying current month consumption by category.

### 4. 🔐 Robust Multi-User Authentication & Security
- **Multi-User Isolation**: User-specific data filtering and isolated transaction ledgers.
- **Cryptographic Security**: Passwords stored exclusively as **SHA-256 cryptographic hashes**.
- **Brute-Force Attack Protection**: Automatic 60-second account lockout following 3 consecutive incorrect attempts.
- **OTP & Mobile Verification**: SMS-simulated 6-digit OTP verification pipeline for multi-factor account validation.
- **Self-Service Password Reset**: Secure credential reset mechanism with mobile confirmation.

### 5. ⚙️ Preferences, Data Export & Management
- **Excel Report Generator**: One-click download of the complete financial ledger formatted as `.xlsx`.
- **User Data Reset**: Safe, profile-specific transaction purge with two-step confirmation.

---

## 🛠 System Architecture & Tech Stack

| Layer | Technologies / Libraries |
| :--- | :--- |
| **Frontend & UI** | [Streamlit](https://streamlit.io/) (Wide Mode), Custom CSS3 (Modern Glassmorphic Design System, Inter/Outfit Typography) |
| **Data Visualizations** | [Plotly Express](https://plotly.com/python/plotly-express/), [Plotly Graph Objects](https://plotly.com/python/graph-objects/), [Matplotlib](https://matplotlib.org/) |
| **Machine Learning** | [Scikit-Learn](https://scikit-learn.org/) (`LinearRegression`, `r2_score`, `mean_absolute_error`) |
| **Data Manipulation** | [Pandas](https://pandas.pydata.org/), [NumPy](https://numpy.org/) |
| **Security & Auth** | Python `hashlib` (SHA-256), Session State Management |
| **Export Engines** | [OpenPyXL](https://openpyxl.readthedocs.io/) (Excel `.xlsx` generation) |
| **Storage / Database** | Persistent structured CSV storage engines |

---

## 🧠 Data Science & ML Pipeline

```mermaid
graph TD
    A[Raw Expense Transactions] --> B[Data Cleaning & Normalization]
    B --> C[Aggregate Monthly Expenditure per User]
    C --> D[Feature Engineering: Time Index & Lag Features]
    D --> E[Train Linear Regression Model]
    E --> F[Forecast Next Month Obligation]
    E --> G[Compute R² Score & MAE Confidence]
    F --> H[Actionable Financial Advisory & Buffer Recommendation]
    G --> H
```

1. **Data Ingestion & Cleaning**: Transaction timestamps are parsed, formatted into monthly periods, and grouped by transaction type.
2. **Feature Engineering**: Time-indexed sequence generation and temporal lag feature engineering (`spent_lag_1`, `spent_lag_2`, `spent_lag_3`, and rolling 3-month averages).
3. **Model Training**: Linear Regression models the trajectory:
   $$\hat{Y}_{t+1} = \beta_0 + \beta_1 \cdot t$$
4. **Validation & Evaluation**: Model performance is assessed using Coefficient of Determination ($R^2$) and Mean Absolute Error ($MAE$):
   $$R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}, \quad MAE = \frac{1}{n}\sum_{i=1}^n |y_i - \hat{y}_i|$$
5. **Safety Margin Calculation**:
   $$\text{Recommended Reserve} = \max(0, \hat{Y}_{t+1} + MAE)$$

---

## 📁 Repository Structure

```text
Smart-Expense-Analyzer-And-Budget-Prediction/
│
├── Project.py                        # Main Streamlit Application (Dashboard, AI Forecast, Alerts, Settings)
├── auth_extended.py                  # Extended Authentication (Mobile verification, OTP, Password Reset)
├── model_train.py                    # Scikit-Learn Model Training & Evaluation logic
├── Style.css                         # Modern CSS styling (KPIs, navigation badges, form themes)
│
├── Gantt Chart.py                    # Project timeline visualization script
├── convert_csv.py                    # Wide-to-long format data transformation utility
├── csv generate and wide format.py   # Synthetic financial data & lag feature generation script
│
├── smart_expense_dataset.csv         # Core transaction ledger database
├── synthetic_expense_data_wide.csv   # Pre-engineered dataset with lag & rolling features
├── users.csv                         # User account repository (SHA-256 password hashes)
├── user_mobiles.csv                  # User mobile verification status database
├── login_attempts.csv                # Authentication audit log
│
├── gantt_chart.png                   # Generated project schedule chart
├── images.png                        # Application visual asset
├── flow.txt                          # High-level pipeline workflow notes
│
├── dataset/                          # Datasets and auxiliary data storage
├── exports/                          # Generated user spreadsheet exports
├── logs/                             # System and error logs
├── reports/                          # Generated financial analysis reports
├── backups/                          # Data backup directory
└── Document/                         # Academic documentation & final project reports (.docx)
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python **3.8** or higher
- `pip` package manager
- Recommended: Virtual environment (`venv` or `conda`)

### 1. Clone the Repository
```bash
git clone https://github.com/Krupal9265/Smart-Expense-Analyzer-And-Budget-Prediction.git
cd Smart-Expense-Analyzer-And-Budget-Prediction
```

### 2. Set Up Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Required Dependencies
```bash
pip install streamlit pandas plotly scikit-learn numpy openpyxl matplotlib
```

*(Optional) Create a `requirements.txt` file:*
```text
streamlit>=1.28.0
pandas>=2.0.0
plotly>=5.15.0
scikit-learn>=1.3.0
numpy>=1.24.0
openpyxl>=3.1.0
matplotlib>=3.7.0
```
Then install via:
```bash
pip install -r requirements.txt
```

---

## 🖥️ Running the Application

### Launch the Streamlit Web App:
```bash
streamlit run Project.py
```
After executing, the local web server will launch at:
```text
Local URL: http://localhost:8501
Network URL: http://<your-local-ip>:8501
```

### Auxiliary Scripts:
- **Generate Project Gantt Chart**:
  ```bash
  python "Gantt Chart.py"
  ```
- **Generate Synthetic Data & Lag Features**:
  ```bash
  python "csv generate and wide format.py"
  ```
- **Transform Wide-Format Datasets**:
  ```bash
  python convert_csv.py
  ```

---

## 🔑 Default Demo Credentials

You can log in directly with any of the pre-configured accounts or create a new account via the **Create Account** tab:

| Username | Password | Role | Description |
| :--- | :--- | :--- | :--- |
| `biguser` | `1234` | Demo User | Pre-loaded with extensive historical transactions for ML forecasting |
| `smalluser` | `5678` | Demo User | Standard user account |

---

## 🔍 Module Deep Dive

### 1. `Project.py`
The primary application entry point. Implements:
- Streamlit application configuration and responsive page routing.
- Custom CSS injection from `Style.css`.
- Session state management (User sessions, lockout timers, navigation state).
- Dashboard rendering with 4 KPI summary cards and tabbed Plotly charts.
- AI Prediction module with linear regression fitting and trend diagnostics.
- Budget Alert module with progress bar visualization and daily burn rate calculation.
- User profile settings, mobile verification rendering, and Excel export.

### 2. `model_train.py`
Encapsulates machine learning logic:
- Ingests user monthly expense records.
- Creates sequential temporal indexes.
- Fits `LinearRegression` using `scikit-learn`.
- Predicts next month's total expenditure.
- Evaluates $R^2$ accuracy score and $MAE$ error margin.

### 3. `auth_extended.py`
Modular security and authentication engine:
- Manages mobile numbers and verification flags in `user_mobiles.csv`.
- Generates 6-digit OTP codes with visual simulation for testing.
- Implements self-service password reset with old password validation and SHA-256 updating.

### 4. `Style.css`
Custom design system enhancing Streamlit UI:
- Modern card elevations and border-radii.
- High-contrast KPI color themes (`kpi-green`, `kpi-red`, `kpi-blue`, `kpi-purple`, `kpi-orange`).
- Styled tab navigation, input fields, and custom button states.

---

## 📅 Project Timeline & Gantt Chart

The project was executed over an 8-week structured software and data science development lifecycle:

| Week | Task Description | Status |
| :---: | :--- | :---: |
| **W1** | Problem Identification & Requirement Analysis | Completed |
| **W2** | Dataset Search & Ingestion from Kaggle | Completed |
| **W3** | Data Cleaning, Normalization & Modification | Completed |
| **W4** | Machine Learning Model Architecture & Training | Completed |
| **W5** | UI Design, Modern Theme & Authentication System | Completed |
| **W6** | Dashboard, Predictive Charts & Budget Alerts | Completed |
| **W7** | Screenshots, Export Features & Academic Documentation | Completed |
| **W8** | Testing, Polish & Final Improvements | Completed |

```text
Run `python "Gantt Chart.py"` to generate and view `gantt_chart.png`.
```

---

## 📄 License & Acknowledgments

- **Developer**: Krupal Bhavsar
- **Repository**: [Krupal9265/Smart-Expense-Analyzer-And-Budget-Prediction](https://github.com/Krupal9265/Smart-Expense-Analyzer-And-Budget-Prediction)
- Developed as a comprehensive Final Year Data Science & Full-Stack Machine Learning Project.

---

<div align="center">
  <sub>Built with ❤️ using Streamlit, Scikit-Learn & Plotly.</sub>
</div>
