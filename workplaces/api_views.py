from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from employees.permissions import (
    IsAdministratorOrReadOnly,
    IsSupervisorOrAdministrator,
)

from .models import Workplace
from .serializers import WorkplaceMoveSerializer, WorkplaceSerializer


class WorkplaceViewSet(viewsets.ModelViewSet):
    queryset = Workplace.objects.select_related("employee").all()
    serializer_class = WorkplaceSerializer
    permission_classes = [IsAdministratorOrReadOnly]


class WorkplaceMoveAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsSupervisorOrAdministrator,
    ]

    @extend_schema(
        request=WorkplaceMoveSerializer,
        responses={200: WorkplaceMoveSerializer},
    )
    @transaction.atomic
    def post(self, request):
        serializer = WorkplaceMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        employee = serializer.validated_data["employee"]
        target_desk_number = serializer.validated_data["target_desk_number"]

        old_workplace = (
            Workplace.objects.select_for_update()
            .filter(employee=employee)
            .first()
        )

        if old_workplace and old_workplace.desk_number == target_desk_number:
            return Response(
                {
                    "detail": "Сотрудник уже занимает это место.",
                    "desk_number": target_desk_number,
                },
                status=status.HTTP_200_OK,
            )

        target_workplace = (
            Workplace.objects.select_for_update()
            .filter(desk_number=target_desk_number)
            .first()
        )

        if target_workplace is None:
            raise ValidationError(
                {
                    "target_desk_number": (
                        "Такого рабочего места нет. "
                        "Создать его может только администратор."
                    )
                }
            )

        if target_workplace.employee_id is not None:
            raise ValidationError(
                {"target_desk_number": "Это рабочее место уже занято."}
            )

        if old_workplace:
            old_workplace.employee = None
            old_workplace.save()

        target_workplace.employee = employee

        try:
            target_workplace.save()
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict)

        return Response(
            {
                "detail": "Рабочее место сотрудника успешно изменено.",
                "employee_id": employee.pk,
                "target_desk_number": target_desk_number,
            },
            status=status.HTTP_200_OK,
        )
