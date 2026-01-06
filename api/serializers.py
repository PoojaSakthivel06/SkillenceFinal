# api/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import  JobSeekerProfile
from .models import HirerCompany


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User(
            username=validated_data['username'],
            email=validated_data['email']
        )
        user.set_password(validated_data['password'])
        user.save()
        return user

class HirerCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = HirerCompany
        fields = '__all__'
        read_only_fields = ['user', 'acknowledged_at', 'created_at']



class JobSeekerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobSeekerProfile
        fields = '__all__'
        read_only_fields = ['user']


