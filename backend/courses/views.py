from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Course
from .serializers import CourseSerializer, CourseListSerializer
from .permissions import IsInstructor, IsAdmin, IsCourseOwnerOrAdmin


class CourseViewSet(viewsets.ModelViewSet):

    queryset = Course.objects.all().select_related('instructor').prefetch_related('modules')

    def get_serializer_class(self):
        if self.action == 'list':
            return CourseListSerializer
        return CourseSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]

        elif self.action == 'create':
            permission_classes = [IsAuthenticated, IsInstructor | IsAdmin]

        else:
            permission_classes = [IsAuthenticated, IsCourseOwnerOrAdmin]

        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)


