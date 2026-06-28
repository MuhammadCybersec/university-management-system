# Generated manually to normalize existing linked student login credentials.

from django.contrib.auth.hashers import make_password
from django.db import migrations


def normalize_student_login_credentials(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    User = apps.get_model("auth", "User")
    Group = apps.get_model("auth", "Group")

    student_group, created = Group.objects.get_or_create(name="Student")

    for student in Student.objects.select_related("user").all():
        roll = (student.roll or "").strip()
        user = student.user
        name_parts = (student.name or "").split(maxsplit=1)

        duplicate_user = User.objects.filter(username=roll).exclude(
            pk=user.pk
        ).exists()

        if duplicate_user:
            raise RuntimeError(
                f"Username {roll} already exists and cannot be assigned to student {student.pk}."
            )

        # Existing linked student accounts are normalized once so roll / roll login works.
        user.username = roll
        user.password = make_password(roll)
        user.email = student.email or ""
        user.first_name = name_parts[0] if name_parts else ""
        user.last_name = name_parts[1] if len(name_parts) > 1 else ""
        user.save()
        user.groups.add(student_group)


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0015_require_student_user"),
    ]

    operations = [
        migrations.RunPython(
            normalize_student_login_credentials,
            migrations.RunPython.noop,
        ),
    ]
