from rest_framework import serializers
from .models import Resume,JobDescription

class JobDescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = '__all__'

class ResumeSeriaalizer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = '__all__'
