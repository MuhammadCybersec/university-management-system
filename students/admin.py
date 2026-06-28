from django.contrib import admin
from .models import Student, Department, Attendance, Result, Fee, Notice, Subject
from .models import Timetable, Teacher, AuditLog
# Register your models here.


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    # Show the linked account so admins can confirm that login access was created.
    list_display = ("roll", "name", "department", "semester", "user")
    search_fields = ("roll", "name", "user__username")
    list_filter = ("department", "semester")
    readonly_fields = ("user",)

    # The Student model creates/syncs the User automatically, so admins should not hand-pick it.
    fieldsets = (
        (
            "Login Account",
            {
                "fields": ("user",),
                "description": (
                    "The linked User is created automatically. Username and "
                    "default password both match the roll number."
                ),
            },
        ),
        (
            "Student Information",
            {
                "fields": (
                    "roll",
                    "name",
                    "age",
                    "semester",
                    "department",
                    "email",
                    "phone",
                    "address",
                    "admission_date",
                    "photo",
                )
            },
        ),
    )


admin.site.register(Department)
admin.site.register(Attendance)
admin.site.register(Result)
# Fee admin panel mein show hogi
admin.site.register(Fee)
# Notice admin panel mein show hoga
admin.site.register(Notice)
admin.site.register(Subject)
admin.site.register(Timetable)
admin.site.register(Teacher)
admin.site.register(AuditLog)
