from rest_framework import serializers
from .models import Course, Module


class ModuleSerializer(serializers.ModelSerializer):

    class Meta:
        model  = Module
        fields = ['id', 'title', 'description', 'order', 'created_at']
        read_only_fields = ['id', 'created_at']


class CourseSerializer(serializers.ModelSerializer):

    modules = ModuleSerializer(many=True, read_only=True)
    instructor_name = serializers.SerializerMethodField()

    class Meta:
        model  = Course
        fields = ['id', 'title', 'description', 'instructor', 'instructor_name', 'modules', 'created_at', 'updated_at']
        read_only_fields = ['id', 'instructor', 'created_at', 'updated_at']

    def get_instructor_name(self, obj):
        return f'{obj.instructor.first_name} {obj.instructor.last_name}'


class CourseListSerializer(serializers.ModelSerializer):

    instructor_name = serializers.SerializerMethodField()

    class Meta:
        model  = Course
        fields = ['id', 'title', 'description', 'instructor_name', 'created_at']

    def get_instructor_name(self, obj):
        return f'{obj.instructor.first_name} {obj.instructor.last_name}'

