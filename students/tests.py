from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from .models import Department, Student


class StudentAccountWorkflowTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Computer Science")
        self.admin_group = Group.objects.create(name="Admin")
        self.admin_user = User.objects.create_user(
            username="admin",
            password="adminpass",
            is_staff=True,
        )
        self.admin_user.groups.add(self.admin_group)

    def test_student_save_creates_login_user_and_group(self):
        student = Student.objects.create(
            roll="CS101",
            name="Ali Khan",
            age=20,
            department=self.department,
            email="ali@example.com",
        )

        self.assertIsNotNone(student.user)
        self.assertEqual(student.user.username, "CS101")
        self.assertTrue(student.user.check_password("CS101"))
        self.assertTrue(student.user.groups.filter(name="Student").exists())

    def test_add_student_page_creates_login_user(self):
        client = Client()
        client.login(username="admin", password="adminpass")

        response = client.post(
            reverse("add_student"),
            {
                "roll": "CS102",
                "name": "Sara Ahmed",
                "age": 21,
                "semester": 1,
                "department": self.department.id,
                "email": "sara@example.com",
            },
        )

        self.assertEqual(response.status_code, 302)
        student = Student.objects.get(roll="CS102")
        self.assertEqual(student.user.username, "CS102")
        self.assertTrue(client.login(username="CS102", password="CS102"))

    def test_duplicate_username_is_rejected_when_linked_to_another_student(self):
        Student.objects.create(
            roll="CS103",
            name="First Student",
            age=20,
            department=self.department,
        )

        duplicate = Student(
            roll="CS103",
            name="Second Student",
            age=22,
            department=self.department,
        )

        with self.assertRaises(ValidationError):
            duplicate.clean()

    def test_student_dashboard_shows_friendly_error_for_unlinked_student_user(self):
        student_group, created = Group.objects.get_or_create(name="Student")
        orphan_user = User.objects.create_user(
            username="orphan",
            password="orphanpass",
        )
        orphan_user.groups.add(student_group)

        client = Client()
        client.login(username="orphan", password="orphanpass")
        response = client.get(reverse("dashboard"), follow=True)

        self.assertContains(response, "Student profile not linked to this account.")
