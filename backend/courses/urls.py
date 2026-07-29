from rest_framework_nested import routers
from .views import CourseViewSet, ModuleViewSet

router = routers.DefaultRouter()
router.register(r'courses', CourseViewSet, basename='course')

courses_router = routers.NestedDefaultRouter(router, r'courses', lookup='course')
courses_router.register(r'modules', ModuleViewSet, basename='course-module')

urlpatterns = router.urls + courses_router.urls