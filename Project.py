import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


plt.style.use("default")
sns.set_theme(style="whitegrid")

# Load the dataset
@st.cache_data
def load_data():
    return pd.read_csv("Job_Salary.csv")

df = load_data()


# App title
st.title("💼 Job Salary Explorer (Tech Roles in India)")

# Section 1: Dataset Overview
st.header("1. Dataset Overview")
st.subheader("1.1 Preview")
st.write(df.head())

st.subheader("1.2 Summary Statistics")
st.write(df.describe())

# Sidebar Filters
st.sidebar.header("🔍 Filters")
locations = st.sidebar.multiselect("Select Location", df["Location"].unique())
roles = st.sidebar.multiselect("Select Job Role", df["Job Roles"].unique())
statuses = st.sidebar.multiselect("Employment Status", df["Employment Status"].unique(), default=df["Employment Status"].unique())

# Apply filters
filtered_df = df[
    (df["Location"].isin(locations)) &
    (df["Job Roles"].isin(roles)) &
    (df["Employment Status"].isin(statuses))
]

# Section 2: Filtered Data Display
st.header("2. Filtered Dataset")
st.write(f"Showing {len(filtered_df)} rows after filtering:")
st.dataframe(filtered_df)

# Section 3: Visualizations
st.header("3. Visualizations")

# === 3.1 Average Salary by Company ===
st.subheader("3.1 💰 Average Salary by Company")
if not filtered_df.empty and filtered_df["Salary"].notnull().sum() > 0:
    salary_by_company = filtered_df.groupby("Company Name")["Salary"].mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
    salary_by_company.plot(kind="bar", ax=ax, color="orange")
    ax.set_facecolor('white')
    ax.set_title("Average Salary per Company", color='black')
    ax.set_ylabel("Salary (INR)", color='black')
    ax.set_xlabel("Company", color='black')
    plt.xticks(rotation=45, ha="right", color='black')
    ax.set_ylabel("Salary (INR)", color='black')
    import matplotlib.ticker as ticker
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: f'{int(x/100000)}L'))
    st.pyplot(fig)
else:
    st.warning("⚠ No salary data available for selected filters.")

# === 3.2 Salary Distribution by Job Title ===
st.subheader("3.2 📊 Salary Distribution by Job Title")
if not filtered_df.empty:
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
    sns.boxplot(data=filtered_df, x="Job Title", y="Salary", ax=ax, palette="coolwarm")
    ax.set_facecolor('white')
    ax.set_title("Salary Range per Job Title", color='black')
    ax.set_xlabel("Job Title", color='black')
    ax.set_ylabel("Salary (INR)", color='black')
    import matplotlib.ticker as ticker
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: f'{int(x/100000)}L'))
    plt.xticks(rotation=45, ha="right", color='black')
    plt.yticks(color='black')
    st.pyplot(fig)
else:
    st.warning("⚠ No job title data available for selected filters.")

# === 3.3 Rating Distribution ===
st.subheader("3.3 ⭐ Company Rating Distribution")
if not filtered_df.empty:
    fig, ax = plt.subplots(figsize=(8, 5), facecolor='white')
    sns.histplot(filtered_df["Rating"], bins=10, kde=True, color="purple", ax=ax)
    ax.bar([1, 2, 3], [100, 200, 150], color="red")
    ax.set_facecolor('white')
    ax.set_xlabel("Company Rating", color='black')
    ax.set_title("Distribution of Company Ratings", color='black')
    plt.xticks(color='black')
    plt.yticks(color='black')
    st.pyplot(fig)
    
else:
    st.warning("⚠ No rating data available for selected filters.")

# === 3.4 Salaries Reported by Location ===
st.subheader("3.4 📍 Salaries Reported by Location")
if not filtered_df.empty and filtered_df["Salaries Reported"].notnull().sum() > 0:
    reported = filtered_df.groupby("Location")["Salaries Reported"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
    reported.plot(kind="barh", color="green", ax=ax)
    ax.set_facecolor('white')
    ax.set_title("Reported Salaries per Location", color='black')
    ax.set_xlabel("Salaries Reported", color='black')
    ax.set_ylabel("Location", color='black')
    plt.xticks(color='black')
    plt.yticks(color='black')
    st.pyplot(fig)
else:
    st.warning("⚠ No reported salary data available for selected filters.")

# === 3.5 Employment Status Pie Chart ===
st.subheader("3.5 🧑‍💼 Employment Status Breakdown")
status_count = filtered_df["Employment Status"].value_counts()
if not status_count.empty:
    fig, ax = plt.subplots()
    ax.pie(status_count, labels=status_count.index, autopct="%1.1f%%", startangle=90, textprops={'color': "black"})
    ax.set_title("Employment Status Distribution", color='black')
    st.pyplot(fig)
else:
    st.warning("⚠ No employment status data for selected filters.")
    
#===3.6 Top Tier Companies Avg Salary ===
st.subheader("3.6 🏢 Top Tier Companies Offering Highest Average Salaries")
if not filtered_df.empty and filtered_df["Salary"].notnull().sum() > 0:
    top_companies = (
        filtered_df.groupby(["Company Name","Job Roles","Job Title"])["Salary"]
        .mean()
        .sort_values(ascending=False)
        .head(15)  # Top 10 companies
    )

    st.write("Top 10 companies by average salary:")
    st.dataframe(top_companies.reset_index().rename(columns={"Salary": "Avg Salary (INR)"}))

# Footer
st.markdown("---")
st.markdown("📊 *Built with Streamlit* | Data: Job Salary CSV")