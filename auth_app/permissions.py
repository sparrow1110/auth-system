from rest_framework.permissions import BasePermission
from .models import AccessRule, UserRole


class RBACPermission(BasePermission):
    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        if not user or not user.is_active:
            return False

        element_name = getattr(view, 'element_name', None)
        if not element_name:
            return False

        user_roles = UserRole.objects.filter(user=user).values_list('role_id', flat=True)
        rules = AccessRule.objects.filter(role__id__in=user_roles, element__name=element_name)

        if not rules.exists():
            return False

        rule = rules.first()
        method = request.method

        if method == 'GET':
            if 'list' in request.path:
                return rule.read_all
            else:
                return rule.read or rule.read_all

        if method == 'POST':
            return rule.create
        if method in ['PUT', 'PATCH']:
            return rule.update or rule.update_all
        if method == 'DELETE':
            return rule.delete or rule.delete_all

        return False