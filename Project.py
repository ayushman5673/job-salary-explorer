import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Job salary explorer (tech roles in India)",
    page_icon=":material/analytics:",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    data = pd.read_csv("Job_Salary.csv")
    data["Salary (LPA)"] = (data["Salary"] / 100_000).round(2)
    return data


def format_lpa(value: float) -> str:
    return f"₹{value:,.1f}L"


def build_boxplot_df(
    data: pd.DataFrame,
    group_col: str,
    top_n: int | None,
    hide_outliers: bool,
) -> pd.DataFrame:
    if top_n is not None:
        top_groups = data[group_col].value_counts().head(top_n).index
        data = data[data[group_col].isin(top_groups)]

    rows = []
    for name, group in data.groupby(group_col):
        values = group["Salary (LPA)"].dropna()
        if values.empty:
            continue
        q1 = float(values.quantile(0.25))
        median = float(values.quantile(0.50))
        q3 = float(values.quantile(0.75))
        iqr = q3 - q1
        if hide_outliers:
            low = float(max(values.min(), q1 - 1.5 * iqr))
            high = float(min(values.max(), q3 + 1.5 * iqr))
        else:
            low = float(values.min())
            high = float(values.max())

        rows.append(
            {
                "Label": f"{name} (n={len(values)})",
                "Min": round(low, 2),
                "Q1": round(q1, 2),
                "Median": round(median, 2),
                "Q3": round(q3, 2),
                "Max": round(high, 2),
            }
        )

    result = pd.DataFrame(rows)
    if result.empty:
        return result
    # Sort ascending so the highest-median group appears at the top of a horizontal chart.
    return result.sort_values("Median", ascending=True).reset_index(drop=True)


def reset_filters() -> None:
    st.session_state.locations = []
    st.session_state.roles = []
    st.session_state.statuses = []
    st.session_state.min_reports = 1
    st.session_state.top_n = 15
    st.session_state.hide_outliers = True


df = load_data()
all_locations = sorted(df["Location"].unique())
all_roles = sorted(df["Job Roles"].unique())
all_statuses = sorted(df["Employment Status"].unique())
max_reports = int(df["Salaries Reported"].max())

# Initialize filter defaults in session state once
st.session_state.setdefault("locations", [])
st.session_state.setdefault("roles", [])
st.session_state.setdefault("statuses", [])
st.session_state.setdefault("min_reports", 1)
st.session_state.setdefault("top_n", 15)
st.session_state.setdefault("hide_outliers", True)

# Sidebar filters
with st.sidebar:
    st.header("Filters", anchor=False)
    st.caption("Leave a multi-select empty to include all options.")

    locations = st.multiselect(
        "Locations",
        options=all_locations,
        placeholder="All locations",
        key="locations",
    )
    roles = st.multiselect(
        "Job roles",
        options=all_roles,
        placeholder="All job roles",
        key="roles",
    )
    statuses = st.pills(
        "Employment status",
        options=all_statuses,
        selection_mode="multi",
        key="statuses",
    )

    st.divider()
    st.subheader("Chart readability", anchor=False)
    top_n = st.slider(
        "Max items in ranked charts",
        min_value=5,
        max_value=30,
        step=1,
        key="top_n",
        help="Caps high-cardinality charts (companies and job titles) so bars and labels stay readable.",
    )
    min_reports = st.number_input(
        "Minimum salaries reported",
        min_value=1,
        max_value=max_reports,
        step=1,
        key="min_reports",
        help="Filters out low-sample entries when comparing company averages.",
    )
    hide_outliers = st.toggle(
        "Clip extreme salary outliers",
        key="hide_outliers",
        help="Limits boxplot whiskers to 1.5x IQR so typical salary ranges stay visible.",
    )

    st.divider()
    st.button(
        "Reset filters",
        icon=":material/restart_alt:",
        width="stretch",
        on_click=reset_filters,
    )

# Apply filters (empty multi-select means "all")
filtered_df = df.copy()
if locations:
    filtered_df = filtered_df[filtered_df["Location"].isin(locations)]
if roles:
    filtered_df = filtered_df[filtered_df["Job Roles"].isin(roles)]
if statuses:
    filtered_df = filtered_df[filtered_df["Employment Status"].isin(statuses)]
if min_reports > 1:
    filtered_df = filtered_df[filtered_df["Salaries Reported"] >= min_reports]

# Header & active filter summary
st.title("Job salary explorer", icon=":material/analytics:", anchor=False)
location_label = ", ".join(locations) if locations else "All locations"
role_label = ", ".join(roles) if roles else "All roles"
status_label = ", ".join(statuses) if statuses else "All statuses"
st.caption(
    f"Tech roles in India · Showing {len(filtered_df):,} of {len(df):,} entries · "
    f"{location_label} · {role_label} · {status_label} · Min {min_reports} reported"
)

if filtered_df.empty:
    st.warning(
        "Try removing one or more filters or lowering the minimum salaries reported.",
        title="No matching rows",
        icon=":material/filter_alt_off:",
    )
    st.stop()

# KPI row
with st.container(horizontal=True):
    st.metric("Entries", f"{len(filtered_df):,}", border=True)
    st.metric(
        "Median salary",
        format_lpa(float(filtered_df["Salary (LPA)"].median())),
        border=True,
    )
    st.metric(
        "Average salary",
        format_lpa(float(filtered_df["Salary (LPA)"].mean())),
        border=True,
    )
    st.metric(
        "Average rating",
        f"{filtered_df['Rating'].mean():.2f} / 5",
        border=True,
    )
    st.metric(
        "Unique companies",
        f"{filtered_df['Company Name'].nunique():,}",
        border=True,
    )

# Tabbed workspace keeps multi-city and multi-role views organized
tab_salaries, tab_distributions, tab_locations, tab_data = st.tabs(
    [
        ":material/payments: Salaries",
        ":material/pie_chart: Distributions",
        ":material/location_on: Locations",
        ":material/table_view: Top companies & data",
    ]
)

with tab_salaries:
    with st.card(
        f"Top {top_n} companies by average salary",
        icon=":material/business:",
        caption="Horizontal bars sorted by average annual salary (INR Lakhs). Hover any bar for entry counts.",
    ):
        company_stats = (
            filtered_df.groupby("Company Name", as_index=False)
            .agg(
                Avg_LPA=("Salary (LPA)", "mean"),
                Entries=("Salary", "size"),
                Reports=("Salaries Reported", "sum"),
                Avg_Rating=("Rating", "mean"),
            )
            .sort_values("Avg_LPA", ascending=False)
            .head(top_n)
            .sort_values("Avg_LPA", ascending=True)
        )
        company_stats["Avg_LPA"] = company_stats["Avg_LPA"].round(2)
        company_stats["Avg_Rating"] = company_stats["Avg_Rating"].round(2)
        company_stats = company_stats.rename(
            columns={
                "Company Name": "Company",
                "Avg_LPA": "Avg salary (LPA)",
                "Reports": "Salaries reported",
                "Avg_Rating": "Avg rating",
            }
        )
        top_company = company_stats.iloc[-1]
        bar_height = max(280, 60 + 26 * len(company_stats))
        st.echarts_chart(
            {
                "tooltip": {
                    "trigger": "axis",
                    "axisPointer": {"type": "shadow"},
                },
                "grid": {"left": 16, "right": 32, "top": 16, "bottom": 36, "containLabel": True},
                "dataset": {"source": company_stats},
                "xAxis": {
                    "type": "value",
                    "name": "LPA (INR)",
                    "nameLocation": "middle",
                    "nameGap": 24,
                    "axisLabel": {"formatter": "%.0fL"},
                },
                "yAxis": {
                    "type": "category",
                    "axisLabel": {"width": 180, "overflow": "truncate"},
                },
                "series": [
                    {
                        "type": "bar",
                        "name": "Avg salary (LPA)",
                        "encode": {
                            "x": "Avg salary (LPA)",
                            "y": "Company",
                            "tooltip": [
                                "Avg salary (LPA)",
                                "Entries",
                                "Salaries reported",
                                "Avg rating",
                            ],
                        },
                        "tooltip": {"valueFormatter": "plain"},
                    }
                ],
            },
            height=bar_height,
            alt=(
                f"Top {len(company_stats)} companies by average salary; "
                f"highest is {top_company['Company']} at {top_company['Avg salary (LPA)']} LPA"
            ),
        )

    with st.card(
        "Salary range comparison",
        icon=":material/analytics:",
        caption="Grouped by broad job role by default to prevent crowding across 195 raw job titles.",
    ) as card:
        group_choice = card.header_extras.segmented_control(
            "Group salary ranges by",
            options=["Job Roles", "Top Job Titles"],
            default="Job Roles",
            required=True,
            label_visibility="collapsed",
            key="box_group",
        )
        group_col = "Job Roles" if group_choice == "Job Roles" else "Job Title"
        limit = None if group_col == "Job Roles" else top_n
        box_df = build_boxplot_df(filtered_df, group_col, limit, hide_outliers)

        if not box_df.empty:
            box_height = max(300, 60 + 28 * len(box_df))
            top_group = box_df.iloc[-1]
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "item"},
                    "grid": {"left": 16, "right": 32, "top": 16, "bottom": 40, "containLabel": True},
                    "dataset": {"source": box_df},
                    "xAxis": {
                        "type": "value",
                        "name": "Salary (LPA)",
                        "nameLocation": "middle",
                        "nameGap": 26,
                        "axisLabel": {"formatter": "%.0fL"},
                    },
                    "yAxis": {
                        "type": "category",
                        "axisLabel": {"width": 200, "overflow": "truncate"},
                    },
                    "series": [
                        {
                            "name": "Salary (LPA)",
                            "type": "boxplot",
                            "encode": {
                                "x": ["Min", "Q1", "Median", "Q3", "Max"],
                                "y": "Label",
                            },
                            "tooltip": {
                                "formatter": (
                                    "<b>{b}</b><br/>"
                                    "Max: {@Max}L<br/>"
                                    "Q3: {@Q3}L<br/>"
                                    "Median: {@Median}L<br/>"
                                    "Q1: {@Q1}L<br/>"
                                    "Min: {@Min}L"
                                )
                            },
                        }
                    ],
                },
                height=box_height,
                alt=(
                    f"Salary ranges by {group_col.lower()}; "
                    f"highest median is {top_group['Label']} at {top_group['Median']} LPA"
                ),
            )
            if hide_outliers:
                st.caption("Whiskers are clipped to 1.5x IQR. Toggle off 'Clip extreme salary outliers' in the sidebar to see the full min–max range.")
        else:
            st.info("Not enough salary data to draw ranges for the current filters.")

with tab_distributions:
    col_rating, col_status = st.columns(2)

    with col_rating.card(
        "Company rating distribution",
        icon=":material/star:",
        caption="Number of entries across rating bands (1.0 to 5.0).",
    ):
        bins = [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.001]
        labels = ["1.0–1.5", "1.5–2.0", "2.0–2.5", "2.5–3.0", "3.0–3.5", "3.5–4.0", "4.0–4.5", "4.5–5.0"]
        binned = pd.cut(
            filtered_df["Rating"],
            bins=bins,
            labels=labels,
            include_lowest=True,
            right=False,
        )
        rating_counts = binned.value_counts().reindex(labels, fill_value=0).reset_index()
        rating_counts.columns = ["Rating band", "Entries"]
        peak_band = rating_counts.loc[rating_counts["Entries"].idxmax()]

        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
                "grid": {"left": 16, "right": 16, "top": 16, "bottom": 36, "containLabel": True},
                "dataset": {"source": rating_counts},
                "xAxis": {"type": "category"},
                "yAxis": {"type": "value", "name": "Entries"},
                "series": [
                    {
                        "type": "bar",
                        "name": "Entries",
                        "encode": {"x": "Rating band", "y": "Entries"},
                    }
                ],
            },
            height=340,
            alt=f"Company ratings clustered most heavily in the {peak_band['Rating band']} band ({peak_band['Entries']} entries)",
        )

    with col_status.card(
        "Employment status breakdown",
        icon=":material/badge:",
        caption="Share and count of entries by employment type.",
    ):
        status_df = filtered_df["Employment Status"].value_counts().reset_index()
        status_df.columns = ["Status", "Entries"]
        top_status = status_df.iloc[0]

        st.echarts_chart(
            {
                "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
                "legend": {"bottom": 0},
                "dataset": {"source": status_df},
                "series": [
                    {
                        "type": "pie",
                        "radius": ["45%", "72%"],
                        "center": ["50%", "44%"],
                        "label": {"formatter": "{b}: {d}%"},
                        "encode": {"itemName": "Status", "value": "Entries"},
                    }
                ],
            },
            height=340,
            alt=f"Employment status breakdown led by {top_status['Status']} with {top_status['Entries']} entries",
        )

with tab_locations:
    col_loc_vol, col_loc_sal = st.columns(2)

    loc_summary = (
        filtered_df.groupby("Location", as_index=False)
        .agg(
            Reports=("Salaries Reported", "sum"),
            Median_LPA=("Salary (LPA)", "median"),
            Entries=("Salary", "size"),
        )
    )

    with col_loc_vol.card(
        "Salaries reported by location",
        icon=":material/group:",
        caption="Total reported salary submissions per location.",
    ):
        vol_df = loc_summary.sort_values("Reports", ascending=True).rename(
            columns={"Reports": "Salaries reported"}
        )
        top_loc = vol_df.iloc[-1]
        loc_height = max(300, 60 + 28 * len(vol_df))
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
                "grid": {"left": 16, "right": 24, "top": 16, "bottom": 36, "containLabel": True},
                "dataset": {"source": vol_df},
                "xAxis": {"type": "value", "name": "Reports", "nameLocation": "middle", "nameGap": 24},
                "yAxis": {"type": "category"},
                "series": [
                    {
                        "type": "bar",
                        "name": "Salaries reported",
                        "encode": {
                            "x": "Salaries reported",
                            "y": "Location",
                            "tooltip": ["Salaries reported", "Entries"],
                        },
                    }
                ],
            },
            height=loc_height,
            alt=f"Salaries reported by location, led by {top_loc['Location']} with {top_loc['Salaries reported']} reports",
        )

    with col_loc_sal.card(
        "Median salary by location",
        icon=":material/currency_rupee:",
        caption="Median annual salary (LPA) to reduce distortion from outliers.",
    ):
        sal_df = loc_summary.sort_values("Median_LPA", ascending=True).copy()
        sal_df["Median_LPA"] = sal_df["Median_LPA"].round(2)
        sal_df = sal_df.rename(columns={"Median_LPA": "Median salary (LPA)"})
        top_sal_loc = sal_df.iloc[-1]
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
                "grid": {"left": 16, "right": 24, "top": 16, "bottom": 36, "containLabel": True},
                "dataset": {"source": sal_df},
                "xAxis": {
                    "type": "value",
                    "name": "LPA (INR)",
                    "nameLocation": "middle",
                    "nameGap": 24,
                    "axisLabel": {"formatter": "%.0fL"},
                },
                "yAxis": {"type": "category"},
                "series": [
                    {
                        "type": "bar",
                        "name": "Median salary (LPA)",
                        "encode": {
                            "x": "Median salary (LPA)",
                            "y": "Location",
                            "tooltip": ["Median salary (LPA)", "Entries"],
                        },
                    }
                ],
            },
            height=loc_height,
            alt=f"Median salary by location, highest in {top_sal_loc['Location']} at {top_sal_loc['Median salary (LPA)']} LPA",
        )

with tab_data:
    with st.card(
        f"Top {top_n} highest-paying company roles",
        icon=":material/workspace_premium:",
        caption="Grouped by company, job role, and job title, matching the sidebar limit.",
    ):
        top_companies = (
            filtered_df.groupby(["Company Name", "Job Roles", "Job Title"], as_index=False)
            .agg(
                Avg_Salary=("Salary", "mean"),
                Avg_LPA=("Salary (LPA)", "mean"),
                Avg_Rating=("Rating", "mean"),
                Salaries_Reported=("Salaries Reported", "sum"),
            )
            .sort_values("Avg_Salary", ascending=False)
            .head(top_n)
            .reset_index(drop=True)
        )
        st.dataframe(
            top_companies,
            hide_index=True,
            width="stretch",
            alt=f"Top {len(top_companies)} highest-paying company and role combinations",
            column_config={
                "Company Name": st.column_config.TextColumn("Company"),
                "Job Roles": st.column_config.TextColumn("Role"),
                "Job Title": st.column_config.TextColumn("Job title"),
                "Avg_Salary": st.column_config.NumberColumn("Avg salary (INR)", format="₹%,.0f"),
                "Avg_LPA": st.column_config.NumberColumn("Avg salary (LPA)", format="%.2fL"),
                "Avg_Rating": st.column_config.NumberColumn("Avg rating", format="%.2f"),
                "Salaries_Reported": st.column_config.NumberColumn("Reports", format="%d"),
            },
        )

    with st.card(
        "Filtered dataset",
        icon=":material/dataset:",
        caption=f"{len(filtered_df):,} matching entries ready to search, sort, or export.",
    ) as data_card:
        data_card.header_extras.download_button(
            "Download CSV",
            data=filtered_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_job_salaries.csv",
            mime="text/csv",
            icon=":material/download:",
        )
        st.dataframe(
            filtered_df,
            hide_index=True,
            width="stretch",
            alt=f"Filtered job salary table with {len(filtered_df)} rows",
            column_config={
                "Salary": st.column_config.NumberColumn("Salary (INR)", format="₹%,.0f"),
                "Salary (LPA)": st.column_config.NumberColumn("Salary (LPA)", format="%.2fL"),
                "Rating": st.column_config.NumberColumn("Rating", format="%.1f"),
            },
        )

    with st.expander("Summary statistics", icon=":material/summarize:"):
        st.dataframe(
            filtered_df.drop(columns=["Salary (LPA)"]).describe().round(2),
            width="stretch",
            alt="Summary statistics for numerical columns in the filtered dataset",
        )

st.divider()
st.caption("Built with Streamlit · Interactive charts powered by Apache ECharts · Data: Job_Salary.csv")
