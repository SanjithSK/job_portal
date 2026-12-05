from django.contrib import admin

from .models import Applicant, JobPost

admin.site.register(JobPost)
admin.site.register(Applicant)
