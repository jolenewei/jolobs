from jobspy import scrape_jobs


def scrape_linkedin(search_term, location="United States", num_results=20, hours_old=24):
    """Scrape LinkedIn job listings via jobspy."""
    jobs = scrape_jobs(
        site_name=["linkedin"],
        search_term=search_term,
        location=location,
        is_remote=True,
        results_wanted=num_results,
        hours_old=hours_old,
        linkedin_fetch_description=True,
    )

    # Keep only the columns we care about
    columns = [
        "title",
        "company",
        "location",
        "job_url",
        "salary_min",
        "salary_max",
        "date_posted",
        "description",
    ]
    # Only select columns that exist in the result
    available = [c for c in columns if c in jobs.columns]
    return jobs[available]


if __name__ == "__main__":
    print("Scraping LinkedIn for backend software engineer roles...\n")
    results = scrape_linkedin(search_term="backend software engineer", num_results=10)
    print(f"Found {len(results)} jobs")
    print(results[["title", "company", "location"]].to_string())
