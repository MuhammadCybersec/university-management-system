from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import User

# Create your models here.

#-----------------Department Model-------------
class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

# ---------------- SUBJECT MODEL ----------------

class Subject(models.Model):

    # Subject Name
    name = models.CharField(max_length=100)

    # Kis Department ka subject hai
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.name
    
# ---------------- STUDENT MODEL ----------------
class Student(models.Model):

    # Linked login account for student portal
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    # Roll Number
    roll = models.CharField(
        max_length=20,
        unique=True
    )

    # Student Name
    name = models.CharField(
        max_length=100
    )

    # Student Age
    age = models.IntegerField()

    semester = models.PositiveIntegerField(default=1)

    # Department
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    # Email Address
    email = models.EmailField(
        blank=True,
        null=True
    )

    # Phone Number
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    # Home Address
    address = models.TextField(
        blank=True,
        null=True
    )

    # Admission Date
    admission_date = models.DateField(
        null=True,
        blank=True
    )

    # Student Profile Photo
    photo = models.ImageField(
        upload_to="students/",
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name

    
    #-----------------Attendance Model-------------

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    status = models.CharField(
         max_length=10,
         choices=[
            ("Present", "Present"),
             ("Absent", "Absent")
        ]
    )

    def __str__(self):
        return f"{self.student.name} - {self.date}"

    def clean(self):
        if self.date and self.date > timezone.localdate():
            raise ValidationError({"date": "Attendance date cannot be in the future."})
        return super().clean()
    
    #-----------------Result Model-------------

class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    subject = models.ForeignKey(
    Subject,
    on_delete=models.CASCADE
)

    marks = models.IntegerField()

    def grade(self):
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        else:
            return "F"

    def clean(self):
        if self.marks is not None and not 0 <= self.marks <= 100:
            raise ValidationError({"marks": "Marks must be between 0 and 100."})
        return super().clean()

    def __str__(self):
        return f"{self.student.name} - {self.subject}"
    

    # ----------------- Fee Model -----------------

class Fee(models.Model):

    # Kis student ki fee hai
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    # Fee amount
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    # Due date
    due_date = models.DateField()

    # Paid ya unpaid
    status = models.CharField(
        max_length=10,
        choices=[
            ("Paid", "Paid"),
            ("Unpaid", "Unpaid")
        ],
        default="Unpaid"
    )

    def __str__(self):
        return f"{self.student.name} - {self.amount}"

    def clean(self):
        if self.amount is not None and self.amount < 0:
            raise ValidationError({"amount": "Fee amount cannot be negative."})
        return super().clean()
    

    # ---------------- NOTICE MODEL ----------------

class Notice(models.Model):

    # Notice title
    title = models.CharField(max_length=200)

    # Notice detail
    message = models.TextField()

    # Date automatically save hogi
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

# ---------------- TIMETABLE MODEL ----------------

class Timetable(models.Model):

    # Subject
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE
    )

    # Day
    day = models.CharField(
        max_length=20
    )

    # Start Time
    start_time = models.TimeField()

    # End Time
    end_time = models.TimeField()

    # Room Number
    room = models.CharField(
        max_length=50
    )

    def __str__(self):
        return f"{self.subject} - {self.day}"

    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({"end_time": "End time must be after start time."})
        return super().clean()


# ---------------- TEACHER MODEL ----------------

class Teacher(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # Teacher Name
    name = models.CharField(
        max_length=100
    )

    # Teacher Email
    email = models.EmailField()

    # Teacher Phone
    phone = models.CharField(
        max_length=20
    )

    # Teacher Department
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE
    )

    subjects = models.ManyToManyField(
        Subject,
        blank=True
    )

    def __str__(self):
        return self.name


class AuditLog(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    action = models.CharField(max_length=100)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} - {self.created_at}"
