from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import status
from auth_app.permissions import RBACPermission


class ProductViewSet(ViewSet):
    permission_classes = [RBACPermission]
    element_name = 'products'

    def list(self, request):
        return Response({"data": ["iPhone", "Laptop", "Headphones"]})

    def retrieve(self, request, pk):
        return Response({"id": pk, "name": f"Product {pk}"})

    def create(self, request):
        return Response({"id": 999, "name": request.data.get('name', 'New')}, status=status.HTTP_201_CREATED)

    def update(self, request, pk):
        return Response({"id": pk, "updated": True})

    def destroy(self, request, pk):
        return Response(status=status.HTTP_204_NO_CONTENT)