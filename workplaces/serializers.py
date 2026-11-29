from rest_framework import serializers

from employees.models import Employee

from .models import Workplace


class WorkplaceSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()

    class Meta:
        model = Workplace
        fields = [
            "id",
            "desk_number",
            "employee",
            "employee_name",
            "description",
        ]

    def get_employee_name(self, obj):
        if obj.employee is None:
            return None
        return str(obj.employee)


class WorkplaceMoveSerializer(serializers.Serializer):
    employee_id = serializers.PrimaryKeyRelatedField(
        queryset=Employee.objects.filter(is_active=True),
        source="employee",
    )

    target_desk_number = serializers.IntegerField(min_value=1)

    def validate(self, attrs):
        employee = attrs["employee"]
        target_desk_number = attrs["target_desk_number"]

        target = Workplace.objects.filter(desk_number=target_desk_number).first()

        if target and target.employee_id not in (None, employee.pk):
            raise serializers.ValidationError(
                {"target_desk_number": ("Это рабочее место уже занято.")}
            )

        return attrs
