import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO

st.set_page_config(page_title="Loan & EMI Calculator", layout="wide")

# ---- Custom CSS ----
custom_css = """
<style>
body {background-color: #f7f9fc;}

h1 {
    color: #2a4d69;
    text-align:center;
    font-weight:800;
}

.metric-card {
    padding: 18px;
    border-radius: 16px;
    background: linear-gradient(135deg, #ffffff, #edf3fa);
    box-shadow: 0 4px 10px rgba(0,0,0,0.06);
    text-align:center;
}
.metric-value {font-size: 30px; font-weight:700; color:#1a3c55;}
.metric-label {font-size: 14px; color:#4d6a7a;}

.stButton button {
    background: #2a4d69;
    color: white;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 17px;
}
.stButton button:hover {background: #18334a;}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ---- Helper functions ----
def calculate_emi(principal, annual_rate_percent, tenure_months):
    if annual_rate_percent == 0:
        return principal / tenure_months
    r = annual_rate_percent / 100 / 12
    emi = principal * r * (1 + r)**tenure_months / ((1 + r)**tenure_months - 1)
    return emi

def amortization_schedule(principal, annual_rate_percent, tenure_months, emi, start_date=None):
    schedule = []
    balance = principal
    monthly_rate = annual_rate_percent / 100 / 12

    for n in range(1, tenure_months + 1):
        interest = balance * monthly_rate
        principal_component = emi - interest

        if principal_component > balance:
            principal_component = balance
            emi_actual = interest + principal_component
        else:
            emi_actual = emi

        balance -= principal_component

        schedule.append({
            "Month": n,
            "Payment": round(emi_actual, 2),
            "Principal_Paid": round(principal_component, 2),
            "Interest_Paid": round(interest, 2),
            "Remaining_Balance": round(max(balance, 0), 2)
        })

    df = pd.DataFrame(schedule)

    if start_date:
        try:
            df["Date"] = pd.date_range(start=start_date, periods=len(df), freq="M").date
            df = df[["Date"] + [c for c in df.columns if c != "Date"]]
        except:
            pass

    return df

def to_excel_bytes(df):
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Amortization")
    buffer.seek(0)
    return buffer

# ---- UI ----
st.markdown("<h1>💸 Premium Loan & EMI Calculator</h1>", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    principal = st.number_input("Loan Amount (₹)", value=500000.0, step=1000.0, format="%.2f")

with col2:
    annual_rate = st.number_input("Interest Rate (% per annum)", value=8.5, step=0.1)

with col3:
    tenure_type = st.selectbox("Tenure Type", ["Years", "Months"])
    if tenure_type == "Years":
        yrs = st.number_input("Tenure (Years)", value=10.0, step=0.5)
        tenure_months = int(yrs * 12)
    else:
        tenure_months = int(st.number_input("Tenure (Months)", value=120))

start_date = st.date_input("Loan Start Date")

if st.button("Calculate EMI"):
    emi = calculate_emi(principal, annual_rate, tenure_months)
    total_payment = emi * tenure_months
    total_interest = total_payment - principal

    st.markdown("## 📊 EMI Summary")

    m1, m2, m3 = st.columns(3)

    with m1:
        st.markdown(
            f"<div class='metric-card'><div class='metric-label'>Monthly EMI</div>"
            f"<div class='metric-value'>₹ {emi:,.2f}</div></div>", 
            unsafe_allow_html=True
        )
    with m2:
        st.markdown(
            f"<div class='metric-card'><div class='metric-label'>Total Payment</div>"
            f"<div class='metric-value'>₹ {total_payment:,.2f}</div></div>",
            unsafe_allow_html=True
        )
    with m3:
        st.markdown(
            f"<div class='metric-card'><div class='metric-label'>Total Interest</div>"
            f"<div class='metric-value'>₹ {total_interest:,.2f}</div></div>",
            unsafe_allow_html=True
        )

    df = amortization_schedule(principal, annual_rate, tenure_months, emi, start_date)

    st.markdown("### 📄 Amortization Schedule (First 10 Rows)")
    st.dataframe(df.head(10))

    st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"), "amortization.csv")
    st.download_button("Download Excel", to_excel_bytes(df), "amortization.xlsx")

    st.markdown("### 📈 Monthly Principal vs Interest")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["Month"], df["Principal_Paid"], label="Principal Paid")
    ax.plot(df["Month"], df["Interest_Paid"], label="Interest Paid")
    ax.legend()
    st.pyplot(fig)

    st.markdown("### 🥧 Total Principal vs Interest")
    fig2, ax2 = plt.subplots()
    ax2.pie([principal, total_interest], labels=["Principal", "Interest"], autopct="%1.1f%%")
    st.pyplot(fig2)

st.markdown("<br><hr><center>Made with ❤️ using Streamlit</center>", unsafe_allow_html=True)
