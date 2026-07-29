from rest_framework import serializers
from .models import Course, Module, Enrolment, Submission


class ModuleSerializer(serializers.ModelSerializer):

    class Meta:
        model  = Module
        fields = ['id', 'title', 'description', 'order', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_title(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Module title must be at least 3 characters long.")
        return value.strip()


class CourseSerializer(serializers.ModelSerializer):

    modules = ModuleSerializer(many=True, read_only=True)
    instructor_name = serializers.SerializerMethodField()

    class Meta:
        model  = Course
        fields = ['id', 'title', 'description', 'instructor', 'instructor_name', 'modules', 'created_at', 'updated_at']
        read_only_fields = ['id', 'instructor', 'created_at', 'updated_at']

    def get_instructor_name(self, obj):
        return f'{obj.instructor.first_name} {obj.instructor.last_name}'

    def validate_title(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError("Course title must be at least 5 characters long.")
        return value.strip()

    def validate_description(self, value):
        if value and len(value.strip()) < 10:
            raise serializers.ValidationError("Course description must be at least 10 characters long if provided.")
        return value.strip()


class CourseListSerializer(serializers.ModelSerializer):

    instructor_name = serializers.SerializerMethodField()
    is_enrolled = serializers.SerializerMethodField()

    class Meta:
        model  = Course
        fields = ['id', 'title', 'description', 'instructor_name', 'created_at', 'is_enrolled']

    def get_instructor_name(self, obj):
        return f'{obj.instructor.first_name} {obj.instructor.last_name}'

    def get_is_enrolled(self, obj):
        request = self.context.get('request')

        if request and request.user.is_authenticated and request.user.role == 'student':
            return Enrolment.objects.filter(student=request.user, course=obj).exists()
        return False



class SubmissionSerializer(serializers.ModelSerializer):

    student_email = serializers.ReadOnlyField(source='student.email')
    module_title = serializers.ReadOnlyField(source='module.title')
    
    class Meta:
        model = Submission
        fields = ['id', 'student', 'student_email', 'module', 'module_title', 'content', 'submitted_at']
        read_only_fields = ['id', 'student', 'submitted_at', 'module']

    def validate_content(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Submission content must be at least 10 characters long.")
        return value.strip()

