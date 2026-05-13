from django.urls import include, path

urlpatterns = [
    path('api/', include('app.urls')),
    path('api/auth/', include('accounts.urls')),
]
