import pandas as pd

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes

from django.utils import timezone

from .models import HirerCompany, JobSeekerProfile
from .serializers import (
    SignupSerializer,
    HirerCompanySerializer,
    JobSeekerProfileSerializer
)

# ---------------------------
# SIGNUP
# ---------------------------
class SignupView(APIView):
    def post(self, request):
        serializer = SignupSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Signup successful"},
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------
# CHOOSE ROLE
# ---------------------------
class ChooseRoleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        role = request.data.get('role')

        if role not in ['JOBSEEKER', 'HIRER']:
            return Response({'error': 'Invalid role'}, status=400)

        user = request.user
        user.role = role
        user.save()

        return Response({'message': 'Role saved successfully'})


# ---------------------------
# HIRER + COMPANY + ACKNOWLEDGEMENT
# ---------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_hirer_company(request):
    obj, created = HirerCompany.objects.get_or_create(
        user=request.user
    )

    # Handle acknowledgement
    if request.data.get('acknowledged') is True:
        obj.acknowledged = True
        obj.acknowledged_at = timezone.now()

    serializer = HirerCompanySerializer(
        obj,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()
        return Response(
            {
                "message": "Hirer & Company saved successfully",
                "created": created,
                "acknowledged": obj.acknowledged
            },
            status=status.HTTP_200_OK
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------
# JOB SEEKER PROFILE
# ---------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def set_profile(request):
    profile, created = JobSeekerProfile.objects.get_or_create(
        user=request.user
    )

    serializer = JobSeekerProfileSerializer(
        profile,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()
        return Response(
            {
                "message": "Profile saved successfully",
                "created": created
            },
            status=status.HTTP_200_OK
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------
# MATCH INTERNSHIPS (CORE ENGINE)
# ---------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def match_internships(request):
    user_skills = request.data.get('skills', '')
    location = request.data.get('location', '')
    location_matters = request.data.get('location_matters', False)

    if not user_skills:
        return Response(
            {"error": "Skills are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Normalize user skills
    user_skills_set = {
        s.strip().lower()
        for s in user_skills.split(',')
        if s.strip()
    }

    results = []

    companies = HirerCompany.objects.exclude(job_file='')

    for company in companies:
        try:
            df = pd.read_excel(company.job_file.path)

            # ✅ Normalize column names
            df.columns = df.columns.str.lower().str.strip()
        except Exception as e:
            print("Excel read error:", e)
            continue

        for _, row in df.iterrows():
            company_name = row.get('company_name')
            skills_col = row.get('skill')
            job_position = row.get('job_position')
            location_col = row.get('location')

            # Skip invalid rows
            if not skills_col or str(skills_col).lower() == 'nan':
                continue

            # Normalize job skills
            job_skills = {
                s.strip().lower()
                for s in str(skills_col).split(',')
                if s.strip()
            }

            # ✅ FLEXIBLE skill matching
            skill_match = any(
                us in js or js in us
                for us in user_skills_set
                for js in job_skills
            )

            if not skill_match:
                continue

            # ✅ Location filtering (optional)
            if location_matters and location_col:
                if location.lower() not in str(location_col).lower():
                    continue

            results.append({
                "role": job_position or '',
                "company": company_name or '',
                "location": location_col or '',
                "skills": skills_col,
            })

    return Response(results, status=status.HTTP_200_OK)
