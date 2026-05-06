from django.urls import path
from . import views

urlpatterns = [
    path('get-all-jobs/',views.get_all_jobs,name="get_all_jobs"),
    path("get-job-full-detail/", views.get_job_full_detail,  name="job-get_job_full_detail"),
    path("get-job-categories/",views.get_job_categories, name="get_job_categories"),
]