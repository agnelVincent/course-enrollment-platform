from rest_framework.permissions import BasePermission


class IsInstructor(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'instructor')


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'admin')

class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'student')

class IsCourseOwnerOrAdmin(BasePermission):

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True

        course = obj if hasattr(obj, 'instructor') else obj.course
        return course.instructor == request.user