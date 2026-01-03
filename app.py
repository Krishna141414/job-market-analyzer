import streamlit as st
import requests
import pandas as pd

# ---------------- SALARY HELPER ----------------
def salary_to_lpa(job):
    min_sal = job.get("job_min_salary")
    max_sal = job.get("job_max_salary")

    if min_sal and max_sal:
        avg_salary = (min_sal + max_sal) / 2
        return avg_salary / 100000  # LPA

    return None


# ---------------- FRESHER CHECK ----------------
def is_fresher_job(job):
    keywords = [
        "fresher",
        "entry level",
        "graduate",
        "junior",
        "0-1",
        "no experience",
        "intern"
    ]

    text = (
        (job.get("job_title") or "") +
        (job.get("job_description") or "")
    ).lower()

    return any(word in text for word in keywords)


# ---------------- PAGE SETUP ----------------
st.set_page_config(page_title="Job Market Analyzer", layout="wide")

st.title("Job Market Analyzer")
st.write("Select your job preferences below 👇")

# ---------------- JOB ROLE ----------------
job_role = st.selectbox(
    "Select Job Role",
    [
        "Python Developer",
        "Data Analyst",
        "Software Engineer",
        "Web Developer",
        "AI Engineer",
        "Data Scientist"
    ]
)

# ---------------- EXPERIENCE ----------------
experience = st.radio(
    "Experience Level",
    ["Fresher", "Experienced"]
)

# ---------------- EMPLOYMENT TYPE ----------------
employment_type = st.selectbox(
    "Employment Type",
    ["Full-time", "Part-time", "Internship"]
)

# ---------------- SALARY FILTER ----------------
st.subheader("Salary Preference (in LPA)")

min_salary = st.number_input("Minimum Salary", 0, 100, 3)
max_salary = st.number_input("Maximum Salary", 0, 100, 15)

# ---------------- COUNTRY → CITY ----------------
country_city_map = {
    "India": ["Bangalore", "Delhi", "Mumbai", "Hyderabad"],
    "USA": ["New York", "Washington", "San Francisco"],
    "Japan": ["Tokyo", "Osaka"],
    "Germany": ["Berlin", "Munich"],
    "United Kingdom": ["London", "Manchester"],
    "Remote": ["Remote"]
}

country = st.selectbox("Select Country", list(country_city_map.keys()))
city = st.selectbox("Select City", country_city_map[country])

# ---------------- SEARCH BUTTON ----------------
search = st.button("Search Jobs")

# ---------------- API CALL ----------------
if search:
    st.subheader("Job Results")

    with st.spinner("Fetching live job data..."):

        url = "https://jsearch.p.rapidapi.com/search"
        search_query = f"{job_role} {employment_type} jobs in {city} {country}"

        headers = {
            "X-RapidAPI-Key": "1685b224efmsh6c1975773f09b41p13549cjsnad9afec3e5ef",
            "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
        }

        all_jobs = []

        for page in range(1, 4):  # ~30 jobs
            params = {"query": search_query, "page": page}
            response = requests.get(url, headers=headers, params=params)

            if response.status_code == 200:
                all_jobs.extend(response.json().get("data", []))

        shown_count = 0

        for job in all_jobs:

            # -------- FRESHER FILTER --------
            if experience == "Fresher":
                if not is_fresher_job(job):
                    continue

            # -------- SALARY FILTER --------
            salary_lpa = salary_to_lpa(job)
            if salary_lpa is not None:
                if not (min_salary <= salary_lpa <= max_salary):
                    continue

            job_title = job.get("job_title") or "Not Provided"
            company = (
                job.get("company_name")
                or job.get("employer_name")
                or "Not Provided"
            )
            job_city = job.get("job_city") or city
            job_country = job.get("job_country") or country
            job_type = job.get("job_employment_type") or employment_type
            apply_link = job.get("job_apply_link")

            shown_count += 1

            with st.container():
                st.markdown(f"### {job_title}")
                st.write(f"**Company:** {company}")
                st.write(f"📍 **Location:** {job_city}, {job_country}")
                st.write(f"💼 **Employment Type:** {job_type}")

                if salary_lpa:
                    st.write(f"💰 **Estimated Salary:** {salary_lpa:.1f} LPA")
                else:
                    st.write("💰 **Salary:** Not disclosed")

                if apply_link:
                    st.markdown(f"[👉 Apply Here]({apply_link})")
                else:
                    st.write("Apply link not available")

                st.markdown("---")

        if shown_count == 0:
            st.warning("No jobs matched your filters.")
        else:
            st.success(f"Showing {shown_count} jobs matching your criteria")
