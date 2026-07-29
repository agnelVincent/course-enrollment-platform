from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from .models import Course, Module, Enrolment, Submission
from .serializers import CourseSerializer, CourseListSerializer, ModuleSerializer, SubmissionSerializer
from .permissions import IsInstructor, IsAdmin, IsCourseOwnerOrAdmin
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from rest_framework.response import Response


class CourseViewSet(viewsets.ModelViewSet):

    def get_queryset(self):

        user = self.request.user
        qs = Course.objects.select_related('instructor').prefetch_related('modules')

        if user.role == 'instructor':
            return qs.filter(instructor = user)
        
        return qs

    def get_serializer_class(self):
        if self.action == 'list':
            return CourseListSerializer
        return CourseSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'enrol']:
            permission_classes = [IsAuthenticated]

        elif self.action == 'create':
            permission_classes = [IsAuthenticated, IsInstructor | IsAdmin]

        else:
            permission_classes = [IsAuthenticated, IsCourseOwnerOrAdmin]

        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)


    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def enrol(self, request, pk=None):
        course = self.get_object()
        user = request.user

        if user.role != 'student':
            return Response(
                {"detail": "Only students can enrol in courses."}, status=status.HTTP_403_FORBIDDEN)

        if Enrolment.objects.filter(student=user, course=course).exists():
            return Response(
                {"detail": "You are already enrolled in this course."}, status=status.HTTP_400_BAD_REQUEST)

        Enrolment.objects.create(student=user, course=course)
        
        return Response(
            {"detail": "Successfully enrolled in the course."}, status=status.HTTP_201_CREATED)



    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated])
    def enrolled_students(self, request, pk=None):
        user = request.user

        if user.role != 'admin':
            return Response(
                {"detail": "Only admins can view enrolled students."}, 
                status=status.HTTP_403_FORBIDDEN
            )
            
        course = self.get_object()
        
        enrolments = Enrolment.objects.filter(course=course).select_related('student')
        
        students_data = [
            {
                "id": enrolment.student.id,
                "email": enrolment.student.email,
                "first_name": enrolment.student.first_name,
                "last_name": enrolment.student.last_name,
                "enrolled_at": enrolment.enrolled_at
            }  

            for enrolment in enrolments
        ]
        
        return Response(students_data, status=status.HTTP_200_OK)


class ModuleViewSet(viewsets.ModelViewSet):

    serializer_class = ModuleSerializer

    def get_course(self):

        if not hasattr(self, '_course'):
            self._course = get_object_or_404(Course, pk=self.kwargs['course_pk'])
        return self._course


    def get_queryset(self):
        course = self.get_course()
        user = self.request.user

        if user.role == 'admin':
            return course.modules.all()

        if user.role == 'instructor':
            if course.instructor == user:
                return course.modules.all()
            return Module.objects.none()

        if user.role == 'student':
            if Enrolment.objects.filter(student=user, course=course).exists():
                return course.modules.all()

        return Module.objects.none()


    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAuthenticated, IsCourseOwnerOrAdmin]

        return [permission() for permission in permission_classes]


    def perform_create(self, serializer):
        course = self.get_course()
        user = self.request.user

        if user.role != 'admin' and course.instructor != user:
            raise PermissionDenied("You do not have permission to add modules to this course.")

        serializer.save(course=course)




class SubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = SubmissionSerializer

    def get_queryset(self):

        course_pk = self.kwargs['course_pk']
        module_pk = self.kwargs.get('module_pk') 
        user = self.request.user

        qs = Submission.objects.filter(module__course_id=course_pk)
        
        if module_pk:
            qs = qs.filter(module_id=module_pk)

        if user.role == 'admin':
            return qs
        
        elif user.role == 'instructor':
            return qs.filter(module__course__instructor=user)
        
        elif user.role == 'student':
            return qs.filter(student=user)
            
        return Submission.objects.none()

    def get_permissions(self):
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        module_pk = self.kwargs['module_pk']
        module = get_object_or_404(Module, pk=module_pk)
        
        serializer.save(student=self.request.user, module=module)



