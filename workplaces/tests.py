from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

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
