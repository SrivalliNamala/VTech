from django.urls import path

from .views import (
    DashboardView,
    ExportApplicationsCSV,
    ExportInquiriesCSV,
    ExportProjectsCSV,
    ExportUsersCSV,
)

app_name = 'dashboard'

urlpatterns = [
    path('', DashboardView.as_view(), name='index'),
    path('export/users/', ExportUsersCSV.as_view(), name='export_users'),
    path('export/inquiries/', ExportInquiriesCSV.as_view(), name='export_inquiries'),
    path('export/applications/', ExportApplicationsCSV.as_view(), name='export_applications'),
    path('export/projects/', ExportProjectsCSV.as_view(), name='export_projects'),
]
