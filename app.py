
import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
from datetime import date

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

FILE = "expenses.csv"

if not os.path.exists(FILE):
    pd.DataFrame(columns=[
        "Date", "Category", "Amount", "Description"
    ]).to_csv(FILE, index=False)


def load_data():
    df = pd.read_csv(FILE)
    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])
        df["Amount"] = pd.to_numeric(df["Amount"])
    return df


st.title("💰 Smart Expense Tracker")
st.write("Track, Manage and Analyse Your Daily Expenses")

df = load_data()

# Add expense
st.header("➕ Add New Expense")

with st.form("expense_form"):
    col1, col2 = st.columns(2)

    with col1:
        expense_date = st.date_input(
            "Expense Date", date.today()
        )

        category = st.selectbox(
            "Category",
            ["Food", "Transport", "Shopping",
             "Education", "Entertainment", "Other"]
        )

    with col2:
        amount = st.number_input(
            "Amount (₹)", min_value=1.0, step=10.0
        )

        description = st.text_input("Description")

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        new_data = pd.DataFrame([{
            "Date": str(expense_date),
            "Category": category,
            "Amount": amount,
            "Description": description
        }])

        new_data.to_csv(
            FILE, mode="a", header=False, index=False
        )

        st.success("Expense added successfully!")
        st.rerun()


# Reload records
df = load_data()

st.divider()
st.header("📊 Expense Dashboard")

if not df.empty:

    total = df["Amount"].sum()
    count = len(df)
    average = df["Amount"].mean()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Expenses", f"₹{total:,.2f}")
    col2.metric("Total Records", count)
    col3.metric("Average Expense", f"₹{average:,.2f}")

    # Monthly analysis
    st.subheader("📅 Monthly Expense Analysis")

    df["Month"] = df["Date"].dt.strftime("%Y-%m")

    months = sorted(df["Month"].unique(), reverse=True)

    selected_month = st.selectbox(
        "Select Month", months
    )

    monthly_data = df[df["Month"] == selected_month]

    monthly_total = monthly_data["Amount"].sum()

    st.metric("Selected Month Total", f"₹{monthly_total:,.2f}")

    # Pie chart
    st.subheader("🥧 Category-wise Expense Analysis")

    category_data = monthly_data.groupby(
        "Category"
    )["Amount"].sum()

    fig, ax = plt.subplots()

    ax.pie(
        category_data,
        labels=category_data.index,
        autopct="%1.1f%%",
        startangle=90
    )

    ax.set_title("Monthly Expense Distribution")

    st.pyplot(fig)
    plt.close(fig)

    # Bar chart
    st.subheader("📈 Monthly Spending Chart")

    st.bar_chart(category_data)

    # Spending insight
    highest = category_data.idxmax()

    st.info(
        f"Your highest spending category is {highest}."
    )

    # Expense records
    st.subheader("📋 All Expense Records")

    display_df = df.drop(columns=["Month"])
    st.dataframe(display_df, use_container_width=True)

    # Delete expense
    st.subheader("🗑️ Delete Expense")

    selected_index = st.selectbox(
        "Select record to delete",
        df.index,
        format_func=lambda i:
        f"{df.loc[i, 'Date'].date()} | "
        f"{df.loc[i, 'Category']} | "
        f"₹{df.loc[i, 'Amount']}"
    )

    if st.button("Delete Selected Expense"):
        df.drop(index=selected_index).drop(
            columns=["Month"]
        ).to_csv(FILE, index=False)

        st.success("Expense deleted successfully!")
        st.rerun()

else:
    st.info("No expenses available. Add your first expense!")

st.divider()
st.caption("Smart Expense Tracker | AI & Data Science Mini Project")
