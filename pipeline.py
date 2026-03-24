"""Pipeline: scrape -> dedup -> score -> output top N jobs."""

import json
from datetime import datetime

from scraper import scrape_linkedin
from dedup import filter_new, prune_old
from scorer import score_and_filter, SAMPLE_PROFILE


def run_pipeline(search_term, location="United States", num_results=20, profile=SAMPLE_PROFILE):
    """Run the full scraping pipeline. Returns a list of scored job dicts."""

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Scraping LinkedIn for: {search_term}")
    jobs = scrape_linkedin(search_term, location=location, num_results=num_results)
    print(f"  Scraped {len(jobs)} jobs")

    # Dedup
    jobs = filter_new(jobs)
    print(f"  {len(jobs)} new after dedup")

    if jobs.empty:
        print("  No new jobs to process.")
        return []

    # Score and filter
    jobs = score_and_filter(jobs, profile)
    print(f"  {len(jobs)} passed scoring (min {profile['min_score']})")

    # Prune old dedup entries
    prune_old()

    # Convert to list of dicts for downstream use
    results = jobs.to_dict(orient="records")
    return results


if __name__ == "__main__":
    results = run_pipeline(
        search_term="backend software engineer",
        num_results=15,
    )

    print(f"\n{'='*60}")
    print(f"Pipeline complete: {len(results)} jobs ready for delivery")
    print(f"{'='*60}\n")

    for i, job in enumerate(results, 1):
        print(f"{i}. [{job.get('score', 0)}/100] {job.get('title')} @ {job.get('company')}")
        print(f"   {job.get('location') or 'Remote'} | {job.get('job_url')}")
        print()
