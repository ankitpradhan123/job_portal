from django.db import models


class JobCategory(models.Model):
    """
    Tech stack / category buckets for filtering.
    e.g., Python, Java, .NET, DevOps, Data Engineering
    """
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Job(models.Model):
    EMPLOYMENT_TYPE_CHOICES = [
        ('FULLTIME', 'Full Time'),
        ('PARTTIME', 'Part Time'),
        ('CONTRACTOR', 'Contractor'),
        ('INTERN', 'Intern'),
    ]

    # --- Identity ---
    jsearch_job_id = models.CharField(max_length=255, unique=True)  # from API: job_id
    job_title = models.CharField(max_length=255)

    # --- Employer ---
    employer_name = models.CharField(max_length=255)
    employer_logo = models.URLField(null=True, blank=True)
    employer_website = models.URLField(null=True, blank=True)

    # --- Location ---
    job_location = models.CharField(max_length=255, null=True, blank=True)
    job_city = models.CharField(max_length=100, null=True, blank=True)
    job_state = models.CharField(max_length=100, null=True, blank=True)
    job_country = models.CharField(max_length=10, null=True, blank=True)
    is_remote = models.BooleanField(default=False, null=True)

    # --- Job Info ---
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPE_CHOICES, null=True, blank=True)
    job_description = models.TextField(null=True, blank=True)
    apply_link = models.URLField(null=True, blank=True)
    job_publisher = models.CharField(max_length=100, null=True, blank=True)

    # --- Salary ---
    min_salary = models.FloatField(null=True, blank=True)
    max_salary = models.FloatField(null=True, blank=True)
    salary_period = models.CharField(max_length=20, null=True, blank=True)  # YEAR, MONTH, HOUR

    # --- Categorization ---
    categories = models.ManyToManyField(JobCategory, blank=True)

    # --- Timestamps ---
    job_posted_at = models.DateTimeField(null=True, blank=True)  # from API
    fetched_at = models.DateTimeField(auto_now_add=True)  # when we saved it
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)  # soft delete old jobs

    class Meta:
        ordering = ['-job_posted_at']

    def __str__(self):
        return f"{self.job_title} @ {self.employer_name}"


class JobHighlight(models.Model):
    """
    Stores qualifications and responsibilities from job_highlights field.
    """
    HIGHLIGHT_TYPE = [
        ('qualification', 'Qualification'),
        ('responsibility', 'Responsibility'),
    ]
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='highlights')
    highlight_type = models.CharField(max_length=20, choices=HIGHLIGHT_TYPE)
    text = models.TextField()

    def __str__(self):
        return f"{self.highlight_type} for {self.job.job_title}"


class FetchLog(models.Model):
    """
    Tracks every API call made to JSearch.
    Helps stay within 10,000/month quota.
    """
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]
    query = models.CharField(max_length=500)
    credits_used = models.IntegerField(default=1)  # 1 credit = 1 page = ~10 jobs
    jobs_fetched = models.IntegerField(default=0)
    new_jobs_saved = models.IntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    error_message = models.TextField(null=True, blank=True)
    fetched_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.query} | {self.status} | {self.fetched_at}"