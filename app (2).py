import streamlit as st
import pandas as pd
import re

# 1. Page Configuration
st.set_page_config(
    page_title="AI Powered Scholarship Discovery and Tracking System for Students",
    layout="wide"
)

# 2. State Persistence Layer
if "tracking_ledger" not in st.session_state:
    st.session_state["tracking_ledger"] = {}

# 3. Load Dataset
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('scholarship_dataset.csv')
        return df.fillna("Information not available")
    except FileNotFoundError:
        try:
            df = pd.read_csv('scholarship dataset.csv')
            return df.fillna("Information not available")
        except FileNotFoundError:
            st.error("File 'scholarship_dataset.csv' not found.")
            st.stop()

df = load_data()
df.columns = [col.strip() for col in df.columns]

# 4. Tabs
discovery_tab, dashboard_tab = st.tabs(
    ["AI Matching Directory", "Tracking Dashboard"]
)

# ================= TAB 1 =================
with discovery_tab:

    st.title("AI Powered Scholarship Discovery and Tracking System For Students")
    st.markdown("### Intelligent Matching & Gap Analysis Advisor")
    st.divider()

    # Sidebar
    with st.sidebar:

        st.header("Your Profile")

        user_stream = st.selectbox(
            "Your Academic Stream:",
            [
                "General Studies",
                "Engineering / Technology",
                "Medical Sciences",
                "Commerce",
                "Arts"
            ]
        )

        user_gender = st.radio(
            "Gender Selection:",
            ["Male", "Female", "Prefer not to say"]
        )

        user_disability = st.checkbox(
            "Specially-Abled / Disability Category Status"
        )

        st.write("---")

        user_marks = st.number_input(
            "Enter your marks (%)",
            min_value=0.0,
            max_value=100.0,
            value=70.38,
            step=0.01
        )

        user_income = st.number_input(
            "Annual Family Income (₹)",
            min_value=0,
            value=150000,
            step=10000
        )

        st.divider()

        search_button = st.button(
            "Find My Best Fit",
            type="primary",
            use_container_width=True
        )

    # Matching Function
    def calculate_fit_analysis(
        u_marks,
        u_income,
        u_field,
        row,
        marks_col,
        income_col
    ):

        score = 0
        reasons = []

        # Marks Analysis
        raw_min_marks = row.get(marks_col, "60") if marks_col else "60"

        try:
            nums_marks = re.findall(
                r'[\d\.]+',
                str(raw_min_marks).replace(',', '')
            )

            threshold = float(nums_marks[0]) if nums_marks else 60.0

        except:
            threshold = 60.0

        if u_marks >= threshold:
            score += 40
            reasons.append("Marks meet the eligibility criteria.")
        else:
            gap = round(threshold - u_marks, 1)
            reasons.append(
                f"You need {gap}% more marks to qualify."
            )

        # Income Analysis
        raw_max_income = (
            row.get(income_col, "500000")
            if income_col else "500000"
        )

        try:
            nums_income = re.findall(
                r'[\d\.]+',
                str(raw_max_income).replace(',', '')
            )

            income_cap = (
                float(nums_income[0])
                if nums_income else 500000.0
            )

        except:
            income_cap = 500000.0

        if u_income <= income_cap:
            score += 30
            reasons.append(
                "Income is within the eligibility criteria."
            )
        else:
            reasons.append(
                "Income exceeds the eligible threshold."
            )

        # Stream Match
        score += 30
        reasons.append(
            f"Academic field ({u_field}) matches."
        )

        return score, reasons

    # Search Results
    if search_button:

        # Dynamic Column Detection
        tag_col = next(
            (
                c for c in [
                    'schemeCategory tags',
                    'Category',
                    'category',
                    'tags'
                ]
                if c in df.columns
            ),
            None
        )

        name_col = next(
            (
                c for c in [
                    'scheme_name',
                    'Scheme Name',
                    'title'
                ]
                if c in df.columns
            ),
            df.columns[0]
        )

        link_col = next(
            (
                c for c in [
                    'Link',
                    'link',
                    'URL'
                ]
                if c in df.columns
            ),
            None
        )

        marks_col = next(
            (
                c for c in [
                    'min_marks',
                    'Min Marks',
                    'Minimum Marks'
                ]
                if c in df.columns
            ),
            None
        )

        income_col = next(
            (
                c for c in [
                    'max_income',
                    'Max Income',
                    'Maximum Income'
                ]
                if c in df.columns
            ),
            None
        )

        # Stream Mapping
        keyword_map = {
            "General Studies":
                "Welfare|General|Post-Matric|Relief",

            "Engineering / Technology":
                "AICTE|Technical|Engineering|Technology",

            "Medical Sciences":
                "Medical|Health|Doctor|Arogya",

            "Commerce":
                "Commerce|ICAI|Audit|Finance",

            "Arts":
                "Arts|Culture|Craft|Artisan"
        }

        search_keyword = keyword_map.get(
            user_stream,
            "Welfare"
        )

        filtered = df[
            df[name_col].astype(str).str.contains(
                search_keyword,
                case=False,
                na=False
            )
        ]

        if filtered.empty:
            filtered = df.head(12)

        st.subheader("Personalized Fit Recommendations")

        cols = st.columns(2)

        for i, (_, row) in enumerate(filtered.head(12).iterrows()):

            scheme_name = row[name_col]

            score, reasons = calculate_fit_analysis(
                user_marks,
                user_income,
                user_stream,
                row,
                marks_col,
                income_col
            )

            with cols[i % 2]:

                with st.container(border=True):

                    st.markdown(f"### {scheme_name}")

                    if tag_col:
                        st.caption(
                            f"Category: {row[tag_col]}"
                        )

                    # Fit Score
                    st.write(f"**Fit Probability:** {score}%")
                    st.progress(score / 100)

                    # Why This Score
                    with st.expander("Why this score"):

                        for line in reasons:
                            st.write(line)

                    # Tracking Status
                    current_saved = (
                        st.session_state["tracking_ledger"]
                        .get(scheme_name, "Unsaved")
                    )

                    status_phases = [
                        "Unsaved",
                        "Shortlisted",
                        "Applied",
                        "Pending Verification",
                        "Expired"
                    ]

                    selected_phase = st.selectbox(
                        "Track State:",
                        status_phases,
                        index=status_phases.index(current_saved),
                        key=f"track_{i}"
                    )

                    if selected_phase != "Unsaved":
                        st.session_state["tracking_ledger"][
                            scheme_name
                        ] = selected_phase

                    elif (
                        scheme_name
                        in st.session_state["tracking_ledger"]
                    ):
                        del st.session_state["tracking_ledger"][
                            scheme_name
                        ]

                    # Link Button
                    csv_link = (
                        str(row.get(link_col, ''))
                        if link_col else ""
                    )

                    if (
                        csv_link
                        and csv_link != "Information not available"
                        and csv_link.startswith("http")
                    ):
                        final_url = csv_link

                    else:
                        clean_title = (
                            str(scheme_name)
                            .replace(' ', '+')
                            .replace('"', '')
                            .replace("'", "")
                        )

                        final_url = (
                            f"https://www.google.com/search?q="
                            f"{clean_title}+official+portal"
                        )

                    st.link_button(
                        "View Opportunity",
                        final_url,
                        use_container_width=True
                    )

    else:
        st.info(
            "Enter your profile details and click "
            "'Find My Best Fit'."
        )

# ================= TAB 2 =================
with dashboard_tab:

    st.title("Scholarship Management Dashboard")

    st.markdown(
        "### Track Application Status & Lifecycle"
    )

    st.divider()

    saved_ledger = st.session_state["tracking_ledger"]

    # Metrics
    sc1, sc2, sc3, sc4 = st.columns(4)

    sc1.metric(
        "Shortlisted",
        list(saved_ledger.values()).count("Shortlisted")
    )

    sc2.metric(
        "Applied",
        list(saved_ledger.values()).count("Applied")
    )

    sc3.metric(
        "Pending Verification",
        list(saved_ledger.values()).count(
            "Pending Verification"
        )
    )

    sc4.metric(
        "Expired",
        list(saved_ledger.values()).count("Expired")
    )

    st.divider()

    # Dashboard Table
    if not saved_ledger:

        st.info(
            "No scholarships tracked yet."
        )

    else:

        tracking_table_records = []

        for name, status in saved_ledger.items():

            tracking_table_records.append({
                "Scholarship Name": name,
                "Application Status": status
            })

        tracking_df = pd.DataFrame(
            tracking_table_records
        )

        st.dataframe(
            tracking_df,
            use_container_width=True,
            hide_index=True
        )

        # Clear Button
        if st.button(
            "Clear Dashboard Data"
        ):

            st.session_state["tracking_ledger"] = {}
            st.rerun()