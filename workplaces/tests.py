from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Workplace

Employee = get_user_model()


class WorkplaceValidationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.backend = Employee.objects.create_user(
            username="test_backend",
            password="TestPassword123!",
            first_name="Тест",
            last_name="Backend",
            position="BACKEND",
        )

        cls.frontend = Employee.objects.create_user(
            username="test_frontend",
            password="TestPassword123!",
            first_name="Тест",
            last_name="Frontend",
            position="FRONTEND",
        )

        cls.tester = Employee.objects.create_user(
            username="test_tester",
            password="TestPassword123!",
            first_name="Тест",
            last_name="Тестировщик",
            position="TESTER",
        )

        cls.other = Employee.objects.create_user(
            username="test_other",
            password="TestPassword123!",
            first_name="Тест",
            last_name="Другая должность",
            position="OTHER",
        )

    def test_tester_cannot_sit_next_to_backend(self):
        Workplace.objects.create(
            desk_number=100,
            employee=self.backend,
        )

        with self.assertRaises(ValidationError):
            Workplace.objects.create(
                desk_number=101,
                employee=self.tester,
            )

    def test_backend_cannot_sit_next_to_tester(self):
        Workplace.objects.create(
            desk_number=200,
            employee=self.tester,
        )

        with self.assertRaises(ValidationError):
            Workplace.objects.create(
                desk_number=201,
                employee=self.backend,
            )

    def test_tester_cannot_sit_next_to_frontend(self):
        Workplace.objects.create(
            desk_number=300,
            employee=self.frontend,
        )

        with self.assertRaises(ValidationError):
            Workplace.objects.create(
                desk_number=301,
                employee=self.tester,
            )

    def test_backend_can_sit_next_to_frontend(self):
        Workplace.objects.create(
            desk_number=400,
            employee=self.backend,
        )

        workplace = Workplace(
            desk_number=401,
            employee=self.frontend,
        )

        workplace.full_clean()

    def test_tester_can_sit_next_to_empty_desk(self):
        workplace = Workplace(
            desk_number=501,
            employee=self.tester,
        )

        workplace.full_clean()

    def test_tester_can_sit_next_to_other_position(self):
        Workplace.objects.create(
            desk_number=600,
            employee=self.other,
        )

        workplace = Workplace(
            desk_number=601,
            employee=self.tester,
        )

        workplace.full_clean()

    def test_non_neighboring_tester_and_developer_are_allowed(self):
        Workplace.objects.create(
            desk_number=700,
            employee=self.backend,
        )

        workplace = Workplace(
            desk_number=702,
            employee=self.tester,
        )

        workplace.full_clean()


class WorkplaceAPITests(APITestCase):
    def setUp(self):
        self.visitor = Employee.objects.create_user(
            username="api_visitor",
            password="TestPassword123!",
            position="OTHER",
            system_role="VISITOR",
        )

        self.administrator = Employee.objects.create_user(
            username="api_admin",
            password="TestPassword123!",
            position="OTHER",
            system_role="ADMINISTRATOR",
        )

        self.supervisor = Employee.objects.create_user(
            username="api_supervisor",
            password="TestPassword123!",
            position="OTHER",
            system_role="SUPERVISOR",
        )

        self.employee = Employee.objects.create_user(
            username="api_employee",
            password="TestPassword123!",
            position="OTHER",
        )

        self.workplace_url = reverse("workplace-list")
        self.move_url = reverse("workplace-move")

    def test_visitor_can_view_workplaces(self):
        self.client.force_authenticate(user=self.visitor)

        response = self.client.get(self.workplace_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_visitor_cannot_create_workplace(self):
        self.client.force_authenticate(user=self.visitor)

        response = self.client.post(
            self.workplace_url,
            {
                "desk_number": 8001,
                "employee": None,
                "description": "Тестовое место",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertFalse(Workplace.objects.filter(desk_number=8001).exists())

    def test_administrator_can_create_workplace(self):
        self.client.force_authenticate(user=self.administrator)

        response = self.client.post(
            self.workplace_url,
            {
                "desk_number": 8002,
                "employee": None,
                "description": "Тестовое место",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertTrue(Workplace.objects.filter(desk_number=8002).exists())

    def test_administrator_can_delete_workplace(self):
        workplace = Workplace.objects.create(
            desk_number=8003,
            description="Тестовое место",
        )

        self.client.force_authenticate(user=self.administrator)

        response = self.client.delete(reverse("workplace-detail", args=[workplace.pk]))

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertFalse(Workplace.objects.filter(pk=workplace.pk).exists())

    def test_supervisor_can_move_employee(self):
        old_workplace = Workplace.objects.create(
            desk_number=8100,
            employee=self.employee,
        )

        target_workplace = Workplace.objects.create(
            desk_number=8101,
        )

        self.client.force_authenticate(user=self.supervisor)

        response = self.client.post(
            self.move_url,
            {
                "employee_id": self.employee.pk,
                "target_desk_number": target_workplace.desk_number,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        old_workplace.refresh_from_db()
        target_workplace.refresh_from_db()

        self.assertIsNone(old_workplace.employee)
        self.assertEqual(
            target_workplace.employee_id,
            self.employee.pk,
        )
