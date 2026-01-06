from django.db import models
from django.contrib.auth.models import User

class HirerCompany(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    # Hirer details
    hirer_name = models.CharField(max_length=100, blank=True)
    hirer_contact = models.CharField(max_length=15, blank=True)
    hirer_email = models.EmailField(blank=True)

    # Company details
    company_name = models.CharField(max_length=150, blank=True)
    company_address = models.TextField(blank=True)
    company_email = models.EmailField(blank=True)
    company_contact = models.CharField(max_length=15, blank=True)

    # Acknowledgement
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    # Excel file
    job_file = models.FileField(upload_to='job_excels/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name or self.user.username


class JobSeekerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    contact = models.CharField(max_length=15)
    qualification = models.CharField(max_length=100)
    work_history = models.TextField(blank=True)
    skills = models.TextField(help_text="Comma separated skills")
    projects = models.TextField(blank=True)

    def __str__(self):
        return self.full_name
