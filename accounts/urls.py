from django.urls import path
from . import views

urlpatterns = [
    path('auth/google/', views.google_login, name='google_login'),
    path('auth/status/', views.auth_status, name='auth_status'),
    path('auth/logout/', views.logout_view, name='payments_logout'),
    path('user/', views.user_details, name='user_details'),
    path('plans/', views.list_plans, name='list_plans'),
    path('create-order/', views.create_order, name='create_order'),
    path('webhook/', views.razorpay_webhook, name='razorpay_webhook'),
    path('validate-coupon/', views.validate_coupon, name='validate_coupon'),
]