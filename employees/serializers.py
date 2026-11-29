from django.db import transaction
from rest_framework import serializers

from .models import Employee, EmployeeSkill, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = [
            "id",
            "name",
            "description",
        ]


class EmployeeSkillSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(
        source="skill.name",
        read_only=True,
    )

    class Meta:
        model = EmployeeSkill
        fields = [
            "id",
            "skill",
            "skill_name",
            "level",
        ]


class EmployeeSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    skills = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Skill.objects.all(),
        required=False,
    )

    skill_assignments = EmployeeSkillSerializer(
        source="employee_skills",
        many=True,
        read_only=True,
    )

    system_role = serializers.CharField(
        read_only=True,
    )

    class Meta:
        model = Employee
        fields = [
            "id",
            "username",
            "password",
            "first_name",
            "last_name",
            "middle_name",
            "email",
            "gender",
            "position",
            "hire_date",
            "description",
            "skills",
            "skill_assignments",
            "system_role",
        ]

    @transaction.atomic
    def create(self, validated_data):
        skills = validated_data.pop("skills", [])
        password = validated_data.pop("password")

        employee = Employee.objects.create_user(
            password=password,
            **validated_data,
        )

        EmployeeSkill.objects.bulk_create(
            [
                EmployeeSkill(
                    employee=employee,
                    skill=skill,
                    level=1,
                )
                for skill in skills
            ]
        )

        return employee

    @transaction.atomic
    def update(self, instance, validated_data):
        skills = validated_data.pop("skills", None)
        password = validated_data.pop("password", None)

        for attribute, value in validated_data.items():
            setattr(instance, attribute, value)

        if password:
            instance.set_password(password)

        instance.save()

        if skills is not None:
            EmployeeSkill.objects.filter(employee=instance).delete()

            EmployeeSkill.objects.bulk_create(
                [
                    EmployeeSkill(
                        employee=instance,
                        skill=skill,
                        level=1,
                    )
                    for skill in skills
                ]
            )

        return instance


class AdminEmployeeSerializer(EmployeeSerializer):
    system_role = serializers.ChoiceField(
        choices=Employee.SystemRole.choices,
        required=False,
    )
