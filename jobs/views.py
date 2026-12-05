from django.core.exceptions import ValidationError
from django.core.validators import URLValidator, validate_email
from django.db.models import Count
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Applicant, JobPost

MAX_APPLICATIONS_PER_DAY = 3
_url_validator = URLValidator()


def _serialize_job(job, applicant_count=None):
    data = {
        'id': job.id,
        'title': job.title,
        'description': job.description,
        'location': job.location,
        'created_at': job.created_at.isoformat(),
        'posted_by': job.posted_by,
    }
    if applicant_count is not None:
        data['applicant_count'] = applicant_count
    return data


def _serialize_applicant(applicant):
    return {
        'id': applicant.id,
        'name': applicant.name,
        'email': applicant.email,
        'resume_link': applicant.resume_link,
        'applied_job': applicant.applied_job_id,
        'applied_at': applicant.applied_at.isoformat(),
    }


def _collect_required_strings(data, fields):
    """Return cleaned strings for required fields and any validation errors."""
    cleaned = {}
    errors = {}
    for field, max_length in fields:
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors[field] = 'This field is required and must be a non-empty string.'
            continue
        value = value.strip()
        if max_length is not None and len(value) > max_length:
            errors[field] = f'Ensure this field has no more than {max_length} characters.'
            continue
        cleaned[field] = value
    return cleaned, errors


class JobListCreateView(APIView):
    """List all job posts or create a new job post."""

    def get(self, request):
        jobs = JobPost.objects.all().order_by('-created_at')
        return Response([_serialize_job(job) for job in jobs], status=status.HTTP_200_OK)

    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        cleaned, errors = _collect_required_strings(
            data,
            [
                ('title', 255),
                ('description', None),
                ('location', 255),
                ('posted_by', 255),
            ],
        )
        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        job = JobPost.objects.create(**cleaned)
        return Response(_serialize_job(job), status=status.HTTP_201_CREATED)


class JobSummaryView(APIView):
    """List all jobs with applicant count, sorted by most applied."""

    def get(self, request):
        jobs = JobPost.objects.annotate(
            applicant_count=Count('applicants')
        ).order_by('-applicant_count', '-created_at')
        payload = [
            _serialize_job(job, applicant_count=job.applicant_count)
            for job in jobs
        ]
        return Response(payload, status=status.HTTP_200_OK)


class ApplyJobView(APIView):
    """Apply for a job with a daily per-email rate limit of 3 applications."""

    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        cleaned, errors = _collect_required_strings(
            data,
            [
                ('name', 255),
                ('email', 254),
                ('resume_link', 200),
            ],
        )

        if 'email' in cleaned:
            try:
                validate_email(cleaned['email'])
                cleaned['email'] = cleaned['email'].lower()
            except ValidationError:
                errors['email'] = 'Enter a valid email address.'

        if 'resume_link' in cleaned:
            try:
                _url_validator(cleaned['resume_link'])
            except ValidationError:
                errors['resume_link'] = 'Enter a valid URL.'

        job_id = data.get('applied_job')
        job = None
        if job_id is None or isinstance(job_id, bool):
            errors['applied_job'] = 'This field is required.'
        else:
            try:
                job = JobPost.objects.get(pk=int(job_id))
            except (ValueError, TypeError):
                errors['applied_job'] = 'Must be a valid job ID.'
            except JobPost.DoesNotExist:
                errors['applied_job'] = 'Job post not found.'

        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        today_applications = Applicant.objects.filter(
            email__iexact=cleaned['email'],
            applied_at__date=timezone.localdate(),
        ).count()
        if today_applications >= MAX_APPLICATIONS_PER_DAY:
            return Response(
                {
                    'error': (
                        f'Rate limit exceeded. An email can apply to at most '
                        f'{MAX_APPLICATIONS_PER_DAY} jobs per day.'
                    )
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        applicant = Applicant.objects.create(
            name=cleaned['name'],
            email=cleaned['email'],
            resume_link=cleaned['resume_link'],
            applied_job=job,
        )
        return Response(_serialize_applicant(applicant), status=status.HTTP_201_CREATED)
