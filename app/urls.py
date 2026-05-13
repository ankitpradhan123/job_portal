from django.urls import path

from app.views.company_views import CompanyDetailView, CompanyJobsView, CompanyListView
from app.views.job_views import (
    JobApplicationView,
    JobApplicationsListView,
    JobDetailView,
    JobListView,
    JobSearchView,
    JobSuggestView,
    JobTrendingView,
    SaveJobView,
    SavedJobsListView,
)
from app.views.meta_views import (
    CategoryListView,
    LocationListView,
    PlatformStatsView,
    TagListView,
)
from app.views.payment_views import (
    CreateOrderView,
    MySubscriptionView,
    PlanListView,
    RazorpayWebhookView,
    VerifyPaymentView,
)

urlpatterns = [
    # Jobs
    path('jobs/', JobListView.as_view(), name='job-list'),
    path('jobs/search/', JobSearchView.as_view(), name='job-search'),
    path('jobs/suggest/', JobSuggestView.as_view(), name='job-suggest'),
    path('jobs/trending/', JobTrendingView.as_view(), name='job-trending'),
    path('jobs/saved/', SavedJobsListView.as_view(), name='saved-jobs'),
    path('jobs/applications/', JobApplicationsListView.as_view(), name='job-applications'),
    path('jobs/<uuid:job_id>/', JobDetailView.as_view(), name='job-detail'),
    path('jobs/<uuid:job_id>/save/', SaveJobView.as_view(), name='job-save'),
    path('jobs/<uuid:job_id>/apply/', JobApplicationView.as_view(), name='job-apply'),

    # Companies
    path('companies/', CompanyListView.as_view(), name='company-list'),
    path('companies/<uuid:company_id>/', CompanyDetailView.as_view(), name='company-detail'),
    path('companies/<uuid:company_id>/jobs/', CompanyJobsView.as_view(), name='company-jobs'),

    # Meta / utility
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('tags/', TagListView.as_view(), name='tag-list'),
    path('locations/', LocationListView.as_view(), name='location-list'),
    path('stats/', PlatformStatsView.as_view(), name='platform-stats'),

    # Plans & Payments (Razorpay APIs — built, not yet wired from FE)
    path('plans/', PlanListView.as_view(), name='plan-list'),
    path('subscription/', MySubscriptionView.as_view(), name='my-subscription'),
    path('payments/order/', CreateOrderView.as_view(), name='payment-order'),
    path('payments/verify/', VerifyPaymentView.as_view(), name='payment-verify'),
    path('payments/webhook/razorpay/', RazorpayWebhookView.as_view(), name='payment-webhook-razorpay'),
]
