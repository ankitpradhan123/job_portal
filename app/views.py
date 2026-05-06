from django.core.paginator import Paginator
from django.http import JsonResponse
from app.models import Job, JobCategory
from datetime import timedelta
from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes
from app.auth import api_login_required
"""
GET /api/jobs/
Returns paginated list of active jobs (last 30 days).
Supports filters: title, category, employment_type, is_remote, country
"""
@api_login_required
@api_view(['GET'])
def get_all_jobs(request):
    jobs = Job.objects.filter(is_active=True).prefetch_related("categories")

    # --- Filters ---
    title = request.GET.get("title", "").strip()
    category = request.GET.get("category", "").strip()
    employment_type = request.GET.get("employment_type", "").strip()
    is_remote = request.GET.get("is_remote", "").strip()
    country = request.GET.get("country", "").strip()
    days = request.GET.get("days", "30").strip()

    # Date range filter
    try:
        days_int = int(days)
    except ValueError:
        days_int = 30
    cutoff = timezone.now() - timedelta(days=days_int)
    jobs = jobs.filter(job_posted_at__gte=cutoff)

    if title:
        jobs = jobs.filter(job_title__icontains=title)

    if category:
        jobs = jobs.filter(categories__slug=category)

    if employment_type:
        jobs = jobs.filter(employment_type=employment_type.upper())

    if is_remote in ("true", "false"):
        jobs = jobs.filter(is_remote=(is_remote == "true"))

    if country:
        jobs = jobs.filter(job_country__iexact=country)

    jobs = jobs.order_by("-job_posted_at").distinct()

    # --- Pagination: 20 per page ---
    paginator = Paginator(jobs, 20)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    data = []
    for job in page_obj:
        data.append({
            "id":              job.id,
            "job_title":       job.job_title,
            "employer_name":   job.employer_name,
            "employer_logo":   job.employer_logo,
            "job_location":    job.job_location,
            "is_remote":       job.is_remote,
            "employment_type": job.employment_type,
            "min_salary":      job.min_salary,
            "max_salary":      job.max_salary,
            "salary_period":   job.salary_period,
            "job_posted_at":   job.job_posted_at.isoformat() if job.job_posted_at else None,
            "apply_link":      job.apply_link,
            "categories":      [c.name for c in job.categories.all()],
        })

    return JsonResponse({
        "jobs":       data,
        "total":      paginator.count,
        "page":       page_obj.number,
        "num_pages":  paginator.num_pages,
        "has_next":   page_obj.has_next(),
        "has_prev":   page_obj.has_previous(),
    })



"""
GET /api/jobs/<id>/
Returns full job details including highlights.
"""
@api_login_required
@api_view(['GET'])
def get_job_full_detail(request):
    job_id=request.GET.get("job_id")
    try:
        job = Job.objects.prefetch_related("highlights", "categories").get(id=job_id)
    except Job.DoesNotExist:
        return JsonResponse({"error": "Job not found"}, status=404)

    qualifications = list(
        job.highlights.filter(highlight_type="qualification").values_list("text", flat=True)
    )
    responsibilities = list(
        job.highlights.filter(highlight_type="responsibility").values_list("text", flat=True)
    )

    return JsonResponse({
        "id":               job.id,
        "job_title":        job.job_title,
        "employer_name":    job.employer_name,
        "employer_logo":    job.employer_logo,
        "employer_website": job.employer_website,
        "job_location":     job.job_location,
        "job_city":         job.job_city,
        "job_state":        job.job_state,
        "job_country":      job.job_country,
        "is_remote":        job.is_remote,
        "employment_type":  job.employment_type,
        "job_description":  job.job_description,
        "apply_link":       job.apply_link,
        "min_salary":       job.min_salary,
        "max_salary":       job.max_salary,
        "salary_period":    job.salary_period,
        "job_posted_at":    job.job_posted_at.isoformat() if job.job_posted_at else None,
        "categories":       [c.name for c in job.categories.all()],
        "highlights": {
            "qualifications":   qualifications,
            "responsibilities": responsibilities,
        }
    })


"""
GET /api/categories/
Returns all job categories for filter dropdown.
"""
@api_login_required
@api_view(['GET'])
def get_job_categories(request):
     cats = JobCategory.objects.all().values("name", "slug")
     return JsonResponse({"categories": list(cats)})