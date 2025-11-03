from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets
from .models import User, Role, UserRole, AccessRule, TokenBlacklist
from .permissions import RBACPermission
from .serializers import UserRegisterSerializer, UserProfileSerializer, RoleSerializer, AccessRuleSerializer


class RegisterView(APIView):
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            UserRole.objects.get_or_create(user=user, role=Role.objects.get(name='user'))
            return Response({"message": "Регистрация успешна"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        user = User.objects.filter(email=email, is_active=True).first()
        if user and user.check_password(password):
            token = user.generate_jwt()
            return Response({"token": token})
        return Response({"error": "Неверные данные"}, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    def post(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header.startswith('Bearer '):
            return Response({"detail": "Токен не предоставлен"}, status=status.HTTP_400_BAD_REQUEST)

        token = auth_header.split(' ')[1]

        # Добавляем токен в чёрный список
        TokenBlacklist.objects.get_or_create(token=token)
        return Response({"message": "Выход выполнен успешно. Токен аннулирован."}, status=status.HTTP_200_OK)


class ProfileView(APIView):
    def get(self, request):

        if not request.user:
            return Response({"detail": "Unauthorized"}, status=401)

        return Response({"email": request.user.email})

    def patch(self, request):
        if not getattr(request, 'user', None):
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def delete(self, request):
        if not getattr(request, 'user', None):
            return Response(status=401)
        request.user.is_active = False
        request.user.save()
        return Response({"message": "Аккаунт деактивирован"})


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [RBACPermission]
    element_name = 'rules'


class AccessRuleViewSet(viewsets.ModelViewSet):
    queryset = AccessRule.objects.all()
    serializer_class = AccessRuleSerializer
    permission_classes = [RBACPermission]
    element_name = 'rules'