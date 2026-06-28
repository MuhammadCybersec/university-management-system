from django import forms
from .models import Student
from .models import Attendance
from .models import Result
from .models import Fee
from .models import Notice
from .models import Timetable
from .models import Teacher
#----------------- Student Form ----------------

class StudentForm(forms.ModelForm):

    class Meta:
        model = Student

        fields = [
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
        ]


class StudentProfileForm(forms.ModelForm):

    class Meta:
        model = Student
        fields = [
            "photo",
            "phone",
            "address",
            "email",
        ]

#----------------- Attendance Form ----------------
class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'status']

#----------------- Result Form ----------------

class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['student', 'subject', 'marks']


# ---------------- Fee Form ----------------

class FeeForm(forms.ModelForm):

    class Meta:
        model = Fee

        fields = [
            "student",
            "amount",
            "due_date",
            "status"
        ]


# ---------------- NOTICE FORM ----------------

class NoticeForm(forms.ModelForm):

    class Meta:

        model = Notice

        fields = [
            "title",
            "message"
        ]


        # ---------------- TIMETABLE FORM ----------------

class TimetableForm(forms.ModelForm):

    class Meta:

        model = Timetable

        fields = [
            "subject",
            "day",
            "start_time",
            "end_time",
            "room"
        ]

        # ---------------- TEACHER FORM ----------------

class TeacherForm(forms.ModelForm):

    class Meta:

        model = Teacher

        fields = [
            "user",
            "name",
            "email",
            "phone",
            "department",
            "subjects",
        ]
