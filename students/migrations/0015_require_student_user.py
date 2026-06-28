# Generated manually to repair student login accounts before requiring Student.user.

import django.db.models.deletion
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import migrations, models


def link_existing_students_to_users(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    User = apps.get_model("auth", "User")
    Group = apps.get_model("auth", "Group")

    student_group, created = Group.objects.get_or_create(name="Student")

    for student in Student.objects.all():
        roll = (student.roll or "").strip()
        name_parts = (student.name or "").split(maxsplit=1)

        if not roll:
            raise RuntimeError(
                f"Student id {student.pk} has no roll number, so no username can be created."
            )

        user = student.user

        if user is None:
            user = User.objects.filter(username=roll).first()

            if user is not None:
                linked_elsewhere = Student.objects.filter(user=user).exclude(
                    pk=student.pk
                ).exists()

                if linked_elsewhere:
                    raise RuntimeError(
                        f"Username {roll} is already linked to another student."
                    )

            if user is None:
                # Existing students receive the same default credentials as newly created students.
                user = User.objects.create(
                    username=roll,
                    password=make_password(roll),
                    email=student.email or "",
                    first_name=name_parts[0] if name_parts else "",
                    last_name=name_parts[1] if len(name_parts) > 1 else "",
                )
            else:
                # Repaired student accounts are reset to the documented roll-number password.
                user.password = make_password(roll)
                user.email = student.email or ""
                user.save()

            student.user = user
            student.save(update_fields=["user"])
        else:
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

        # Every linked account must be in the Student group for login routing/navigation.
        student.user.groups.add(student_group)


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0014_student_semester_teacher_subjects_teacher_user_and_more"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(link_existing_students_to_users, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="student",
            name="user",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
