from django.urls import path

from .views import ApplyJobView, JobListCreateView, JobSummaryView

urlpatterns = [
    path('jobs/', JobListCreateView.as_view(), name='job-list-create'),
    path('jobs/summary/', JobSummaryView.as_view(), name='job-summary'),
    path('apply/', ApplyJobView.as_view(), name='apply-job'),
]
