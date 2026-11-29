from rest_framework import viewsets

from .filters import EmployeeFilter
from .models import Employee
from .permissions import IsAdministratorOrReadOnly
from .serializers import AdminEmployeeSerializer, EmployeeSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = (
        Employee.objects.filter(is_active=True)
        .prefetch_related(
            "skills",
            "employee_skills__skill",
            "gallery",
        )
        .order_by("last_name", "first_name")
    )

    permission_classes = [
        IsAdministratorOrReadOnly,
    ]

    filterset_class = EmployeeFilter

    search_fields = [
        "username",
        "first_name",
        "last_name",
        "middle_name",
        "email",
    ]

    ordering_fields = [
        "first_name",
        "last_name",
        "hire_date",
    ]

    ordering = [
        "last_name",
        "first_name",
    ]

    def get_serializer_class(self):
        user = self.request.user

        if user.is_authenticated and (
            user.is_superuser or user.system_role == "ADMINISTRATOR"
        ):
            return AdminEmployeeSerializer

        return EmployeeSerializer
