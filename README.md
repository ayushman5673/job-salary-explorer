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

- **KPI Summary Row**: Displays matching entry count, median salary, average salary, average company rating, and unique companies.
- **Interactive Sidebar Filters**: Filter by **Locations**, **Job roles**, **Employment status** (leaving multi-selects empty includes all options), plus a **Reset filters** button.
- **Chart Readability Controls**:
  - **Max items in ranked charts** slider (`5`–`30`, default `15`) to cap high-cardinality charts (companies and job titles).
  - **Minimum salaries reported** filter to reduce single-entry noise when comparing averages.
  - **Clip extreme salary outliers** toggle (limits boxplot whiskers to `1.5x IQR` so typical salary ranges stay readable).
- **Tabbed Visualizations (Interactive Apache ECharts)**:
  1. **Salaries**:
     - Horizontal bar chart of the **Top N companies by average salary** (in INR Lakhs / LPA).
     - Horizontal boxplot for **Salary range comparison**, grouped by **Job Roles** (`11` categories) by default with a toggle to switch to **Top Job Titles**.
  2. **Distributions**:
     - **Company rating distribution** binned histogram (`1.0` to `5.0`).
     - **Employment status breakdown** donut chart with counts and percentages.
  3. **Locations**:
     - Side-by-side horizontal bar charts for **Salaries reported by location** and **Median salary by location**.
  4. **Top companies & data**:
     - Formatted table of the **Top N highest-paying company roles**.
     - Searchable, sortable **Filtered dataset** table with **CSV download** and expandable **Summary statistics**.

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

## Live Deployment

The Job Salary Explorer dashboard is deployed on Streamlit Community Cloud.

**Live Application:** [Job Salary Explorer](https://jobexplorer.streamlit.app/)

Explore interactive visualizations, filter salary data, compare companies, and analyze employment trends across India directly in your browser.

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
   pip install streamlit pandas
   ```

   *(Note: Interactive charts use Streamlit's built-in Apache ECharts support, so `matplotlib` and `seaborn` are no longer required. Requires Streamlit 1.57+ / tested on 1.69.0.)*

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

   All data loads by default. Use the sidebar filters (**Locations**, **Job roles**, **Employment status**, **Minimum salaries reported**, **Max items in ranked charts**, and **Clip extreme salary outliers**) to slice the data and keep charts readable when viewing multiple cities or roles.

7. **Stop the app:**

   Press `Ctrl + C` in the terminal where Streamlit is running.

### Troubleshooting

- **`FileNotFoundError: Job_Salary.csv`**: Make sure you run `streamlit run Project.py` from the directory containing `Job_Salary.csv`.
- **No matching rows warning**: Remove one or more filters, lower **Minimum salaries reported**, or click **Reset filters** in the sidebar.

## Notes

- **Outlier Handling**: Annual salaries range from `₹2,112` to `₹94,00,000` (median `₹5.0L`, P95 `₹19.0L`). By default, boxplot whiskers are clipped to `1.5x IQR`; toggle off **Clip extreme salary outliers** in the sidebar to see the full min–max span.
- **Caching**: Data loading uses `@st.cache_data`; restart the app or clear the Streamlit cache if you update `Job_Salary.csv`.
