from django.contrib import admin
from .models import Student, Department, Attendance, Result, Fee, Notice, Subject
from .models import Timetable, Teacher, AuditLog
# Register your models here.

admin.site.register(Student)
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
