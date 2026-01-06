from django.contrib import admin
from .models import  JobSeekerProfile
from .models import HirerCompany



admin.site.register(HirerCompany)
admin.site.register(JobSeekerProfile)
