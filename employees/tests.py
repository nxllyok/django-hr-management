from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from employees.models import EmployeeSkill, Skill

Employee = get_user_model()


class EmployeePageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.employee = Employee.objects.create_user(
            username="test_employee",
            password="TestPassword123!",
            first_name="Александр",
            last_name="Иванов",
            email="alexander@example.com",
            position="BACKEND",
        )

        cls.skill = Skill.objects.create(
            name="Python",
            description="Язык программирования",
        )

        EmployeeSkill.objects.create(
            employee=cls.employee,
            skill=cls.skill,
            level=9,
        )

    def test_homepage_status_and_context(self):
        response = self.client.get(reverse("employees:home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "employees/home.html")
        self.assertEqual(response.context["employee_count"], 1)
        self.assertIn(self.employee, response.context["employees"])

    def test_employee_list_status_and_context(self):
        response = self.client.get(reverse("employees:employee_list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "employees/employee_list.html",
        )
        self.assertIn(self.employee, response.context["employees"])

    def test_employee_detail_redirects_anonymous_user(self):
        url = reverse(
            "employees:employee_detail",
            kwargs={"pk": self.employee.pk},
        )

        response = self.client.get(url)

        self.assertRedirects(
            response,
            f"/accounts/login/?next={url}",
        )

    def test_employee_detail_is_available_to_authenticated_user(self):
        self.client.login(
            username="test_employee",
            password="TestPassword123!",
        )

        url = reverse(
            "employees:employee_detail",
            kwargs={"pk": self.employee.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "employees/employee_detail.html",
        )
        self.assertEqual(response.context["employee"], self.employee)
        self.assertContains(response, "Александр")
        self.assertContains(response, "Иванов")
        self.assertContains(response, "Python")
