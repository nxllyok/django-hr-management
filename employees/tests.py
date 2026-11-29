from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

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


class EmployeeAPITests(APITestCase):
    def setUp(self):
        self.visitor = Employee.objects.create_user(
            username="api_visitor",
            password="TestPassword123!",
            system_role="VISITOR",
        )

        self.administrator = Employee.objects.create_user(
            username="api_admin",
            password="TestPassword123!",
            system_role="ADMINISTRATOR",
        )

        self.employee = Employee.objects.create_user(
            username="api_employee",
            password="TestPassword123!",
            first_name="Тест",
            last_name="Сотрудник",
            system_role="VISITOR",
        )

        self.employee_url = f"/api/employees/{self.employee.pk}/"
        self.employee_list_url = "/api/employees/"

    def test_visitor_can_view_employees(self):
        self.client.force_authenticate(user=self.visitor)

        response = self.client.get(self.employee_list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_visitor_cannot_create_employee(self):
        self.client.force_authenticate(user=self.visitor)

        response = self.client.post(
            self.employee_list_url,
            {
                "username": "new_employee",
                "password": "TestPassword123!",
                "first_name": "Новый",
                "last_name": "Сотрудник",
                "position": "BACKEND",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertFalse(Employee.objects.filter(username="new_employee").exists())

    def test_administrator_can_create_employee(self):
        self.client.force_authenticate(user=self.administrator)

        response = self.client.post(
            self.employee_list_url,
            {
                "username": "created_employee",
                "password": "TestPassword123!",
                "first_name": "Новый",
                "last_name": "Сотрудник",
                "position": "BACKEND",
                "system_role": "VISITOR",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertTrue(Employee.objects.filter(username="created_employee").exists())

    def test_visitor_cannot_update_employee(self):
        self.client.force_authenticate(user=self.visitor)

        response = self.client.patch(
            self.employee_url,
            {"first_name": "Изменённое имя"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_administrator_can_update_employee(self):
        self.client.force_authenticate(user=self.administrator)

        response = self.client.patch(
            self.employee_url,
            {"first_name": "Обновлённое имя"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.first_name,
            "Обновлённое имя",
        )

    def test_visitor_cannot_delete_employee(self):
        self.client.force_authenticate(user=self.visitor)

        response = self.client.delete(self.employee_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_administrator_can_delete_employee(self):
        self.client.force_authenticate(user=self.administrator)

        response = self.client.delete(self.employee_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.assertFalse(Employee.objects.filter(pk=self.employee.pk).exists())
