from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import Group, User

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
    STUDENT_GROUP_NAME = "Student"

    # Linked login account for student portal
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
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

    def clean(self):
        super().clean()

        # Keep roll numbers tidy because the roll is also the login username.
        if self.roll:
            self.roll = self.roll.strip()

        if not self.roll:
            return

        # A roll number cannot be used if that username already belongs to a different student.
        users = User.objects.filter(username=self.roll)
        if self.user_id:
            users = users.exclude(pk=self.user_id)

        linked_student = Student.objects.filter(user__username=self.roll)
        if self.pk:
            linked_student = linked_student.exclude(pk=self.pk)

        if users.exists() and linked_student.exists():
            raise ValidationError(
                {
                    "roll": (
                        "A user account with this roll number is already linked "
                        "to another student."
                    )
                }
            )

        if self.user_id and users.exists():
            raise ValidationError(
                {
                    "roll": (
                        "Another user account already uses this roll number as "
                        "its username."
                    )
                }
            )

        if self.user_id:
            other_student = Student.objects.filter(user_id=self.user_id)
            if self.pk:
                other_student = other_student.exclude(pk=self.pk)

            if other_student.exists():
                raise ValidationError(
                    {"user": "This user account is already linked to another student."}
                )

    def _sync_user_details(self, user):
        # Store basic student details on the login account so admin/user lists stay understandable.
        name_parts = self.name.split(maxsplit=1)
        user.first_name = name_parts[0] if name_parts else self.name
        user.last_name = name_parts[1] if len(name_parts) > 1 else ""
        user.email = self.email or ""

        if user.username != self.roll:
            user.username = self.roll

        user.save()

    def _assign_student_group(self, user):
        # Ensure every student login automatically receives Student permissions/navigation.
        student_group, created = Group.objects.get_or_create(
            name=self.STUDENT_GROUP_NAME
        )
        user.groups.add(student_group)

    def _ensure_user_account(self):
        # Reuse an unlinked matching user to repair older records and avoid duplicate usernames.
        if self.user_id:
            user = User.objects.get(pk=self.user_id)
        else:
            user = User.objects.filter(username=self.roll).first()

        if user is None:
            # New students receive the documented default credentials: roll / roll.
            user = User.objects.create_user(
                username=self.roll,
                password=self.roll,
                email=self.email or "",
            )
        elif self.user_id is None:
            # Legacy unlinked users are reset to the default roll password so login works immediately.
            user.set_password(self.roll)
            user.save()

        self.user = user
        self._sync_user_details(user)
        self._assign_student_group(user)

    def save(self, *args, **kwargs):
        # Student creation from forms, admin, shell, or fixtures all pass through this account sync.
        with transaction.atomic():
            self.clean()
            self._ensure_user_account()
            super().save(*args, **kwargs)

    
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
