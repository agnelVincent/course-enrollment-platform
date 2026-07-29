from rest_framework_nested import routers
from .views import CourseViewSet, ModuleViewSet, SubmissionViewSet

router = routers.DefaultRouter()
router.register(r'courses', CourseViewSet, basename='course')

courses_router = routers.NestedDefaultRouter(router, r'courses', lookup='course')
courses_router.register(r'modules', ModuleViewSet, basename='course-module')

courses_router = routers.NestedDefaultRouter(router, r'courses', lookup='course')
courses_router.register(r'modules', ModuleViewSet, basename='course-module')

courses_router.register(r'submissions', SubmissionViewSet, basename='course-submissions')

modules_router = routers.NestedDefaultRouter(courses_router, r'modules', lookup='module')
modules_router.register(r'submissions', SubmissionViewSet, basename='module-submissions')

urlpatterns = router.urls + courses_router.urls + modules_router.urls