# Job Salary Explorer (Tech Roles in India)

An interactive Streamlit dashboard for exploring and visualizing tech job salaries, company ratings, and employment distributions across India using `Job_Salary.csv`.

## Project Structure

```text
.
├── Project.py        # Streamlit web application and visualizations
├── Job_Salary.csv    # Dataset of tech job salaries in India (1,050 rows)
└── README.md         # Project documentation
```

## Features

- **Dataset Overview**: Preview the first few records (`df.head()`) and view numerical summary statistics (`df.describe()`).
- **Interactive Sidebar Filters**: Filter the dataset by **Location**, **Job Role**, and **Employment Status**.
- **Filtered Data Table**: Dynamically displays the matching records and row count.
- **Visualizations**:
  1. **Average Salary by Company** — Bar chart (formatted in Lakhs, `INR`).
  2. **Salary Distribution by Job Title** — Box plot showing salary spread per job title.
  3. **Company Rating Distribution** — Histogram with KDE curve of company ratings.
  4. **Salaries Reported by Location** — Horizontal bar chart of total reported salaries per location.
  5. **Employment Status Breakdown** — Pie chart showing the proportion of each employment type.
  6. **Top Tier Companies Offering Highest Average Salaries** — Table grouped by `Company Name`, `Job Roles`, and `Job Title`.

## Dataset Summary

`Job_Salary.csv` contains **1,050 records** with **no missing values** across 8 columns:

| Column | Description | Notes |
| --- | --- | --- |
| `Rating` | Company rating | Range: `1` – `5` (avg: `3.9`) |
| `Company Name` | Employer name | `910` unique companies |
| `Job Title` | Specific job title | `195` unique titles |
| `Salary` | Annual salary in INR | Range: `2,112` – `9,400,000` (avg: `~719,172`) |
| `Salaries Reported` | Number of reported salaries for the entry | Numeric count |
| `Location` | Work location in India (`10` unique) | Bangalore, Chennai, Hyderabad, Jaipur, Kerala, Kolkata, Madhya Pradesh, Mumbai, New Delhi, Pune |
| `Employment Status` | Type of employment (`3` unique) | Contractor, Full Time, Intern |
| `Job Roles` | Broad tech role category (`11` unique) | Android, Backend, Database, Frontend, IOS, Java, Mobile, Python, SDE, Testing, Web |

## How to Run the Project

### Prerequisites

- Python 3.8+
- `pip` (Python package manager)

### Step-by-Step Instructions

1. **Open a terminal in the project folder** (`Data Analytics`, where `Project.py` and `Job_Salary.csv` are located):

   ```bash
   cd "path/to/Data Analytics"
   ```

2. **(Optional) Create and activate a virtual environment:**

   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install the required packages:**

   ```bash
   pip install streamlit pandas matplotlib seaborn
   ```

4. **Start the Streamlit app:**

   ```bash
   streamlit run Project.py
   ```

   If `streamlit` is not recognized on your `PATH`, run it as a Python module instead:

   ```bash
   python -m streamlit run Project.py
   ```

5. **Open the app in your browser:**

   Streamlit opens it automatically at `http://localhost:8501`. If it does not open automatically, copy the local URL shown in the terminal into your browser.

6. **Explore the data:**

   Use the sidebar to select at least one **Location** and one **Job Role** (along with **Employment Status**) to populate the filtered table and charts.

7. **Stop the app:**

   Press `Ctrl + C` in the terminal where Streamlit is running.

### Troubleshooting

- **`FileNotFoundError: Job_Salary.csv`**: Make sure you run `streamlit run Project.py` from the directory containing `Job_Salary.csv`.
- **Empty charts/table on load**: Select at least one **Location** and one **Job Role** in the sidebar filters.

## Usage Notes & Known Quirks

- **Initial Empty View**: In the sidebar, **Location** and **Job Role** have no default selections while **Employment Status** defaults to all values. Select at least one **Location** and one **Job Role** to populate the filtered table and charts.
- **Rating Distribution Overlay**: Section 3.3 currently overlays a hardcoded red bar series (`ax.bar([1, 2, 3], [100, 200, 150])`) on top of the actual rating histogram.
- **Top Companies Table Count**: Section 3.6 displays the top **15** rows (`head(15)`), though the caption says `"Top 10 companies by average salary:"`.
- **Caching**: Data loading uses `@st.cache_data`; restart the app or clear the Streamlit cache if you update `Job_Salary.csv`.
