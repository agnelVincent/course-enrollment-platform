from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from .models import Course, Module, Enrolment
from .serializers import CourseSerializer, CourseListSerializer, ModuleSerializer
from .permissions import IsInstructor, IsAdmin, IsCourseOwnerOrAdmin
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from rest_framework.response import Response


class CourseViewSet(viewsets.ModelViewSet):

    queryset = Course.objects.all().select_related('instructor').prefetch_related('modules')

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




