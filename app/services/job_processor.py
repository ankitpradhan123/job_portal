import django,os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

import logging
from datetime import datetime, timezone
from app.models import Job, JobHighlight, JobCategory, FetchLog
from app.services.jsearch_service import search_jobs
from app.constants import FETCH_QUERIES, PAGES_PER_QUERY, DATE_POSTED_FILTER

logger = logging.getLogger(__name__)


# Simple keyword-to-category mapping
CATEGORY_KEYWORDS = {
    "python":        ["python", "django", "flask", "fastapi"],
    "java":          ["java", "spring", "spring boot", "j2ee", "hibernate"],
    "javascript":    ["javascript", "typescript", "node", "nodejs", "express"],
    "react":         ["react", "reactjs", "next.js", "nextjs", "redux"],
    "angular":       ["angular", "angularjs"],
    "vue":           ["vue", "vuejs", "nuxt"],
    "frontend":      ["frontend", "front end", "html", "css", "ui developer"],
    "backend":       ["backend", "back end", "rest api", "restful", "microservices"],
    "fullstack":     ["full stack", "fullstack", "mern", "mean", "lamp"],
    "dotnet":        [".net", "c#", "asp.net", "dotnet"],
    "devops":        ["devops", "docker", "kubernetes", "ci/cd", "jenkins", "ansible", "terraform"],
    "cloud":         ["aws", "azure", "gcp", "cloud engineer", "cloud developer"],
    "data":          ["data engineer", "etl", "spark", "kafka", "airflow", "hadoop"],
    "sql":           ["sql", "mysql", "postgresql", "oracle", "mongodb", "database"],
    "datascience":   ["data science", "data scientist", "machine learning", "deep learning", "nlp"],
    "ai":            ["artificial intelligence", "ai engineer", "computer vision", "llm"],
    "mobile":        ["android", "ios", "flutter", "react native", "kotlin", "swift"],
    "testing":       ["qa", "quality assurance", "selenium", "automation tester", "manual tester", "jmeter"],
    "embedded":      ["embedded", "iot", "firmware", "rtos", "embedded c", "vlsi"],
    "security":      ["cybersecurity", "penetration testing", "soc analyst", "network security", "infosec"],
    "blockchain":    ["blockchain", "solidity", "web3", "smart contract"],
    "gamedev":       ["game developer", "unity", "unreal engine"],
    "bi":            ["business intelligence", "power bi", "tableau", "data analyst", "bi developer"],
}


def detect_categories(title: str, description: str) -> list:
    """
    Returns list of JobCategory objects based on job title/description keywords.
    """
    text = (title + " " + description).lower()
    matched = []
    for cat_name, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                matched.append(cat_name)
                break
    return matched


def get_or_create_categories(category_names: list) -> list:
    categories = []
    for name in category_names:
        slug = name.replace(" ", "-").lower()
        cat, _ = JobCategory.objects.get_or_create(
            slug=slug,
            defaults={"name": name.capitalize()}
        )
        categories.append(cat)
    return categories


def parse_posted_at(api_data: dict):
    """Convert API timestamp to datetime."""
    ts = api_data.get("job_posted_at_timestamp")
    if ts:
        return datetime.fromtimestamp(ts, tz=timezone.utc)
    return None


def save_job(api_data: dict) -> tuple:
    """
    Save or update a single job from JSearch API response data.
    Returns (job_object, created_bool)
    """
    jsearch_id = api_data.get("job_id")
    if not jsearch_id:
        return None, False

    posted_at = parse_posted_at(api_data)

    # Pick best apply link
    apply_link = api_data.get("job_apply_link") or ""

    # Employment type — take first if list
    emp_types = api_data.get("job_employment_types") or []
    employment_type = emp_types[0] if emp_types else api_data.get("job_employment_type")

    job, created = Job.objects.update_or_create(
        jsearch_job_id=jsearch_id,
        defaults={
            "job_title":        api_data.get("job_title", ""),
            "employer_name":    api_data.get("employer_name", ""),
            "employer_logo":    api_data.get("employer_logo"),
            "employer_website": api_data.get("employer_website"),
            "job_location":     api_data.get("job_location"),
            "job_city":         api_data.get("job_city"),
            "job_state":        api_data.get("job_state"),
            "job_country":      api_data.get("job_country"),
            "is_remote":        api_data.get("job_is_remote"),
            "employment_type":  employment_type,
            "job_description":  api_data.get("job_description"),
            "apply_link":       apply_link,
            "job_publisher":    api_data.get("job_publisher"),
            "min_salary":       api_data.get("job_min_salary"),
            "max_salary":       api_data.get("job_max_salary"),
            "salary_period":    api_data.get("job_salary_period"),
            "job_posted_at":    posted_at,
            "is_active":        True,
        }
    )

    # Save highlights only for new jobs (avoid duplicates)
    if created:
        highlights = api_data.get("job_highlights", {})

        for text in highlights.get("Qualifications", []):
            JobHighlight.objects.create(job=job, highlight_type="qualification", text=text)

        for text in highlights.get("Responsibilities", []):
            JobHighlight.objects.create(job=job, highlight_type="responsibility", text=text)

    # Always re-detect and set categories
    cat_names = detect_categories(job.job_title, job.job_description or "")
    cat_objects = get_or_create_categories(cat_names)
    job.categories.set(cat_objects)

    return job, created


def run_fetch_cycle():
    """
    Main function called by Celery task.
    Loops through FETCH_QUERIES, calls JSearch, saves to DB.
    """
    total_credits = 0
    total_new = 0

    for query in FETCH_QUERIES:
        jobs_fetched = 0
        new_jobs = 0

        try:
            response = search_jobs(
                query=query,
                num_pages=PAGES_PER_QUERY,
                date_posted=DATE_POSTED_FILTER,
            )

            if not response or response.get("status") != "OK":
                FetchLog.objects.create(
                    query=query,
                    credits_used=0,
                    jobs_fetched=0,
                    new_jobs_saved=0,
                    status="failed",
                    error_message="Bad response from API",
                )
                continue

            jobs_data = response.get("data", [])
            jobs_fetched = len(jobs_data)

            for job_data in jobs_data:
                _, created = save_job(job_data)
                if created:
                    new_jobs += 1

            credits_used = PAGES_PER_QUERY  # each page = 1 credit
            total_credits += credits_used
            total_new += new_jobs

            FetchLog.objects.create(
                query=query,
                credits_used=credits_used,
                jobs_fetched=jobs_fetched,
                new_jobs_saved=new_jobs,
                status="success",
            )

        except Exception as e:
            logger.error(f"Error in fetch cycle for query '{query}': {e}")
            FetchLog.objects.create(
                query=query,
                credits_used=0,
                jobs_fetched=0,
                new_jobs_saved=0,
                status="failed",
                error_message=str(e),
            )

    logger.info(f"Fetch cycle done. Credits used: {total_credits}, New jobs: {total_new}")
    return total_credits, total_new

if __name__ == "__main__":
    run_fetch_cycle()