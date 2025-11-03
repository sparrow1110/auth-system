from django.core.management.base import BaseCommand
from auth_app.models import User, Role, BusinessElement, AccessRule, UserRole


class Command(BaseCommand):
    def handle(self, *args, **options):
        # Роли
        Role.objects.get_or_create(name='admin', defaults={'description': 'Администратор'})
        Role.objects.get_or_create(name='manager', defaults={'description': 'Менеджер'})
        Role.objects.get_or_create(name='user', defaults={'description': 'Пользователь'})

        # Элементы
        elements = ['users', 'products', 'shops', 'orders', 'rules']
        for name in elements:
            BusinessElement.objects.get_or_create(name=name)

        # Админ — полный доступ
        admin_role = Role.objects.get(name='admin')
        for el in BusinessElement.objects.all():
            AccessRule.objects.update_or_create(
                role=admin_role, element=el,
                defaults={f'{field}': True for field in [
                    'read', 'read_all', 'create', 'update', 'update_all', 'delete', 'delete_all'
                ]}
            )

        # Пользователь — только свои продукты
        user_role = Role.objects.get(name='user')
        products = BusinessElement.objects.get(name='products')
        AccessRule.objects.update_or_create(
            role=user_role, element=products,
            defaults={'read': True, 'create': True, 'update': True, 'delete': True}
        )

        # Админ-пользователь
        admin, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={'first_name': 'Admin', 'last_name': 'Root'}
        )
        if created:
            admin.set_password('admin123')
            admin.save()
        UserRole.objects.get_or_create(user=admin, role=admin_role)

        self.stdout.write("Тестовые данные загружены.")