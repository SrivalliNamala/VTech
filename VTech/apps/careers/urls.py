from django.urls import path

from .views import (
    ApplicationStatusView,
    JobApplicationCreateView,
    JobDetailView,
    JobListView,
)

app_name = 'careers'

urlpatterns = [
    path('', JobListView.as_view(), name='list'),
    path('status/', ApplicationStatusView.as_view(), name='status_lookup'),
    path('status/<int:application_id>/', ApplicationStatusView.as_view(), name='application_status'),
    path('<slug:slug>/', JobDetailView.as_view(), name='detail'),
    path('<slug:slug>/apply/', JobApplicationCreateView.as_view(), name='apply'),
]
