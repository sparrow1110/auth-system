from django.urls import path, include
from rest_framework.routers import DefaultRouter
from auth_app import views as auth_views
from business_mock.views import ProductViewSet
from auth_app.views import RoleViewSet, AccessRuleViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'roles', RoleViewSet)
router.register(r'rules', AccessRuleViewSet)

urlpatterns = [
    path('auth/register/', auth_views.RegisterView.as_view()),
    path('auth/login/', auth_views.LoginView.as_view()),
    path('auth/logout/', auth_views.LogoutView.as_view()),
    path('auth/profile/', auth_views.ProfileView.as_view()),
    path('', include(router.urls)),
]