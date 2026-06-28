from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Avg, Sum
from django.utils import timezone
from django.contrib.auth.models import User, Group
from django.http import JsonResponse


from .models import Student, Department, Subject, Attendance, Result, Fee, Notice, Timetable, Teacher, AuditLog
from .forms import StudentForm, StudentProfileForm, AttendanceForm, ResultForm, FeeForm, NoticeForm, TimetableForm, TeacherForm
# ---------------- PDF LIBRARY ----------------

from reportlab.pdfgen import canvas
from openpyxl import Workbook
from django.http import HttpResponse
from django.core.paginator import Paginator

from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
import os


#--------ROLE CHECK FUNCTIONS------------------------------

def is_teacher(user):
    return user.groups.filter(name='Teacher').exists()


def is_student(user):
    return user.groups.filter(name='Student').exists()


def is_admin(user):
    return user.groups.filter(name='Admin').exists()


def is_staff_member(user):
    return is_teacher(user) or is_admin(user)


def get_student_for_user(user):
    return Student.objects.filter(user=user).select_related("department").first()


def get_teacher_for_user(user):
    teacher = Teacher.objects.filter(user=user).prefetch_related("subjects").first()
    if teacher is None and user.email:
        teacher = Teacher.objects.filter(email__iexact=user.email).prefetch_related("subjects").first()
    return teacher


def log_action(user, action, details=""):
    AuditLog.objects.create(user=user, action=action, details=details)


#-----------------HOME PAGE VIEW-----------------------------

def home(request):
    return redirect("dashboard")

#-----------------DASHBOARD VIEW-----------------------------

# ---------------- DASHBOARD ----------------

@login_required
def dashboard(request):
    if is_student(request.user):
        student = get_student_for_user(request.user)

        if student is None:
            messages.error(request, "Student profile not linked to this account.")
            return redirect("notice_list")

        results = Result.objects.filter(student=student)
        attendance_records = Attendance.objects.filter(student=student)
        fees = Fee.objects.filter(student=student)

        total_results = results.count()
        total_present = attendance_records.filter(status="Present").count()
        total_attendance = attendance_records.count()
        average_marks = results.aggregate(Avg("marks"))["marks__avg"] or 0

        if total_attendance > 0:
            attendance_percentage = (total_present * 100) / total_attendance
        else:
            attendance_percentage = 0

        return render(
            request,
            "student_dashboard.html",
            {
                "student": student,
                "total_results": total_results,
                "total_present": total_present,
                "attendance_percentage": attendance_percentage,
                "average_marks": average_marks,
                "gpa": round((average_marks / 100) * 4, 2),
                "paid_fees": fees.filter(status="Paid").count(),
                "pending_fees": fees.filter(status="Unpaid").count(),
                "latest_results": results.order_by("-id")[:5],
                "latest_notices": Notice.objects.order_by("-id")[:5],
            }
        )

    if is_teacher(request.user):
        teacher = get_teacher_for_user(request.user)
        assigned_subjects = teacher.subjects.all() if teacher else Subject.objects.none()
        subject_ids = assigned_subjects.values_list("id", flat=True)

        return render(
            request,
            "teacher_dashboard.html",
            {
                "teacher": teacher,
                "assigned_subjects": assigned_subjects,
                "total_students": Student.objects.count(),
                "total_attendance": Attendance.objects.count(),
                "total_results": Result.objects.filter(subject_id__in=subject_ids).count()
                if teacher else Result.objects.count(),
                "recent_attendance": Attendance.objects.order_by("-date", "-id")[:5],
                "recent_results": Result.objects.filter(subject_id__in=subject_ids).order_by("-id")[:5]
                if teacher else Result.objects.order_by("-id")[:5],
            }
        )
    total_students = Student.objects.count()

    total_departments = Department.objects.count()

    total_subjects = Subject.objects.count()

    total_results = Result.objects.count()

    total_notices = Notice.objects.count()

    total_fees = Fee.objects.count()

    # Unpaid Fee Records

    unpaid_fees = Fee.objects.filter(
    status="Unpaid"
    ).count()


    # Overdue Fee Records

    overdue_fees = Fee.objects.filter(
    status="Unpaid",
    due_date__lt=timezone.now().date()
    ).count()

   # Latest Unpaid Fees

    latest_unpaid_fees = Fee.objects.filter(
    status="Unpaid"
    ).order_by("-id")[:5]


# Attendance Statistics

    total_present = Attendance.objects.filter(
    status="Present"
    ).count()

    total_absent = Attendance.objects.filter(
    status="Absent"
    ).count()

    total_attendance = Attendance.objects.count()

    if total_attendance > 0:


     attendance_percentage = (
     total_present * 100
     ) / total_attendance


    else:


     attendance_percentage = 0





    # Average Marks Of All Results

    average_marks = Result.objects.aggregate(
    Avg("marks")
    )["marks__avg"]


    # Latest Students
    latest_students = Student.objects.order_by("-id")[:5]

     # Latest Notices
    latest_notices = Notice.objects.order_by("-id")[:5]

    # Top Students By Marks

    top_results = Result.objects.order_by(
    "-marks"
    )[:5]


    # Department wise student count
    department_data = Department.objects.annotate(
        total_students=Count("student"))

    return render(
        request,
        "dashboard.html",
        {
            "total_students": total_students,
            "total_departments": total_departments,
            "total_subjects": total_subjects,
            "total_results": total_results,
            "total_notices": total_notices,
            "total_fees": total_fees,
            "unpaid_fees": unpaid_fees,
            "overdue_fees": overdue_fees,
            "latest_unpaid_fees": latest_unpaid_fees,
            "average_marks": average_marks,
            "department_data": department_data,
            "latest_students": latest_students,
            "latest_notices": latest_notices,
            "top_results": top_results,
            "total_present": total_present,
            "total_absent": total_absent,
            "attendance_percentage": attendance_percentage,
        }
    )

#-----------------STUDENT CRUD VIEWS-----------------------------
@login_required
@user_passes_test(is_staff_member)
def student_list(request):
    # Search Query
    query = request.GET.get(
        "q",
        ""
    )

    # Search Student
    if query:
        students = Student.objects.filter(
            name__icontains=query
        )
    else:
        students = Student.objects.all()

    # Pagination
    paginator = Paginator(
        students,
        10
    )

    page_number = request.GET.get(
        "page"
    )

    students = paginator.get_page(
        page_number
    )

    # Render Page
    return render(
        request,
        "student_list.html",
        {
            "students": students,
            "query": query,
            "total_students": paginator.count,
        }
    )


#-----------------ADD STUDENT-----------------------------

@login_required
@user_passes_test(is_staff_member)
def add_student(request):

 if request.method == "POST":

    form = StudentForm(
        request.POST,
        request.FILES
    )

    if form.is_valid():

        # Save Student
        student = form.save()

        # Create User Automatically
        username = student.roll

        if not User.objects.filter(
            username=username
        ).exists():

            user = User.objects.create_user(
                username=username,
                password=username
            )

            # Link User To Student
            student.user = user
            student.save()

            # Add To Student Group
            student_group, created = Group.objects.get_or_create(
                name="Student"
            )

            user.groups.add(
                student_group
            )

        log_action(
            request.user,
            "Student added",
            f"{student.name} ({student.roll})"
        )

        return redirect(
            "student_list"
        )

 else:

    form = StudentForm()

 return render(
    request,
    "add_student.html",
    {
        "form": form
    }
)



#-----------------EDIT STUDENT-----------------------------



@login_required
@user_passes_test(is_staff_member)
def edit_student(request, id):

    # Student record database se lao
    student = get_object_or_404(
        Student,
        id=id
    )

    # Agar form submit hua
    if request.method == "POST":

        # Existing data + uploaded photo
        form = StudentForm(
            request.POST,
            request.FILES,
            instance=student
        )

        # Form valid hai?
        if form.is_valid():

            # Save changes
            form.save()
            log_action(request.user, "Student updated", student.name)

            # Student list page par wapas jao
            return redirect("student_list")

    else:

        # Existing data form mein show karo
        form = StudentForm(
            instance=student
        )

    # Edit page open karo
    return render(
        request,
        "edit_student.html",
        {
            "form": form
        }
    )

#-----------------DELETE STUDENT-----------------------------


@login_required
@user_passes_test(is_staff_member)
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == "POST":
        log_action(request.user, "Student deleted", student.name)
        student.delete()
        return redirect("student_list")

    return render(request, "confirm_delete.html", {"student": student})

#-----------------STUDENT DETAIL VIEW-----------------------------

@login_required
@user_passes_test(is_staff_member)
def student_detail(request, id):
    student = get_object_or_404(Student, id=id)
    return render(request, "student_detail.html", {"student": student})

# ---------------- STUDENT ID CARD ----------------

@login_required
@user_passes_test(is_staff_member)
def student_id_card(request, id):

    student = get_object_or_404(
        Student,
        id=id
    )

    return render(
        request,
        "student_id_card.html",
        {
            "student": student
        }
    )


#-----------------ATTENDANCE (TEACHER ONLY)-----------------------------


@login_required
@user_passes_test(is_teacher)
def mark_attendance(request):

    if request.method == "POST":
        form = AttendanceForm(request.POST)

        if form.is_valid():
            form.save()
            log_action(request.user, "Attendance marked", "Attendance record added")
            return redirect("dashboard")
    else:
        form = AttendanceForm()

    return render(request, "mark_attendance.html", {"form": form})


#-----------------ATTENDANCE REPORT-----------------------------


@login_required
@user_passes_test(is_teacher)
def attendance_report(request):
    records = Attendance.objects.all().order_by('-date')

    return render(request, "attendance_report.html", {
        "records": records
    })


#---RESULT SYSTEM (TEACHER ONLY)ADD RESULT

@login_required
@user_passes_test(is_teacher)
def add_result(request):

    if request.method == "POST":
        form = ResultForm(request.POST)

        if form.is_valid():
            form.save()
            log_action(request.user, "Result added", "Result record added")
            return redirect("result_report")
    else:
        form = ResultForm()

    return render(request, "add_result.html", {"form": form})

#--------------------RESULT REPORT----------------


@login_required
@user_passes_test(is_teacher)
def result_report(request):
    results = Result.objects.all()

    return render(request, "result_report.html", {
        "results": results
    })

#--------------------STUDENT My Result View----------------

@login_required
@user_passes_test(is_student)
def my_result(request):
    student = get_student_for_user(request.user)
    if student is None:
        messages.error(request, "Student profile not linked to this account.")
        return redirect("dashboard")

    results = Result.objects.filter(student=student)
    average_marks = results.aggregate(Avg("marks"))["marks__avg"] or 0

    return render(
        request,
        "my_result.html",
        {
            "results": results,
            "average_marks": average_marks,
            "gpa": round((average_marks / 100) * 4, 2),
        }
    )


@login_required
@user_passes_test(is_student)
def edit_my_profile(request):
    student = get_student_for_user(request.user)
    if student is None:
        messages.error(request, "Student profile not linked to this account.")
        return redirect("dashboard")

    if request.method == "POST":
        form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            log_action(request.user, "Student profile updated", student.name)
            messages.success(request, "Profile updated successfully.")
            return redirect("dashboard")
    else:
        form = StudentProfileForm(instance=student)

    return render(request, "edit_my_profile.html", {"form": form, "student": student})

#--------------------Student Portal-----------------

@login_required
@user_passes_test(is_student)
def my_attendance(request):
    student = get_student_for_user(request.user)
    if student is None:
        messages.error(request, "Student profile not linked to this account.")
        return redirect("dashboard")

    records = Attendance.objects.filter(student=student)

    total_classes = records.count()
    present_count = records.filter(status="Present").count()
    absent_count = records.filter(status="Absent").count()

    if total_classes > 0:
        percentage = round((present_count / total_classes) * 100, 2)
    else:
        percentage = 0

    # Data template ko bhejo
    return render(
        request,
        "my_attendance.html",
        {
            "records": records,
            "total_classes": total_classes,
            "present_count": present_count,
            "absent_count": absent_count,
            "percentage": percentage,
        }
    )


# ---------------- ADD FEE ----------------

@login_required
@user_passes_test(is_teacher)
def add_fee(request):

    # Form submit hua?
    if request.method == "POST":

        form = FeeForm(request.POST)

        # Validation successful?
        if form.is_valid():

            form.save()
            log_action(request.user, "Fee added", "Fee record added")

            return redirect("fee_report")

    else:

        form = FeeForm()

    return render(
        request,
        "add_fee.html",
        {
            "form": form
        }
    )


# ---------------- FEE REPORT ----------------

@login_required
@user_passes_test(is_teacher)
def fee_report(request):

    fees = Fee.objects.all()

    return render(
        request,
        "fee_report.html",
        {
            "fees": fees
        }
    )


# ---------------- MY FEES ----------------

@login_required
@user_passes_test(is_student)
def my_fees(request):
    student = get_student_for_user(request.user)
    if student is None:
        messages.error(request, "Student profile not linked to this account.")
        return redirect("dashboard")

    fees = Fee.objects.filter(student=student)
    total_fees = fees.count()
    paid_fees = fees.filter(status="Paid").count()
    unpaid_fees = fees.filter(status="Unpaid").count()
    total_amount = fees.aggregate(Sum("amount"))["amount__sum"] or 0
    paid_amount = fees.filter(status="Paid").aggregate(Sum("amount"))["amount__sum"] or 0
    unpaid_amount = fees.filter(status="Unpaid").aggregate(Sum("amount"))["amount__sum"] or 0

    return render(
        request,
        "my_fees.html",
        {
            "fees": fees,
            "total_fees": total_fees,
            "paid_fees": paid_fees,
            "unpaid_fees": unpaid_fees,
            "total_amount": total_amount,
            "paid_amount": paid_amount,
            "unpaid_amount": unpaid_amount,
        }
    )

# ---------------- ADD NOTICE ----------------

@login_required
@user_passes_test(is_admin)
def add_notice(request):

    if request.method == "POST":

        form = NoticeForm(request.POST)

        if form.is_valid():

            form.save()
            log_action(request.user, "Notice added", "Notice published")

            return redirect("notice_list")

    else:

        form = NoticeForm()

    return render(
        request,
        "add_notice.html",
        {
            "form": form
        }
    )


# ---------------- NOTICE LIST ----------------

@login_required
def notice_list(request):

    notices = Notice.objects.all().order_by("-created_at")

    return render(
        request,
        "notice_list.html",
        {
            "notices": notices
        }
    )


@login_required
def notice_detail(request, id):
    notice = get_object_or_404(Notice, id=id)
    return render(request, "notice_detail.html", {"notice": notice})


@login_required
@user_passes_test(is_admin)
def audit_logs(request):
    logs = AuditLog.objects.select_related("user").order_by("-created_at")[:100]
    return render(request, "audit_logs.html", {"logs": logs})


@login_required
@user_passes_test(is_staff_member)
def promote_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == "POST":
        student.semester += 1
        student.save()
        log_action(
            request.user,
            "Student promoted",
            f"{student.name} promoted to semester {student.semester}"
        )
        messages.success(request, f"{student.name} promoted to semester {student.semester}.")
        return redirect("student_detail", id=student.id)

    return render(request, "promote_student.html", {"student": student})


# ---------------- ADD TIMETABLE ----------------

@login_required
@user_passes_test(is_staff_member)
def add_timetable(request):

    if request.method == "POST":

        form = TimetableForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect("timetable_list")

    else:

        form = TimetableForm()

    return render(
        request,
        "add_timetable.html",
        {"form": form}
    )


# ---------------- TIMETABLE LIST ----------------

@login_required
def timetable_list(request):

    timetables = Timetable.objects.all()

    return render(
        request,
        "timetable_list.html",
        {"timetables": timetables}
    )


# ---------------- ADD TEACHER ----------------

@login_required
def add_teacher(request):

    if request.method == "POST":

        form = TeacherForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect("teacher_list")

    else:

        form = TeacherForm()

    return render(
        request,
        "add_teacher.html",
        {"form": form}
    )


# ---------------- TEACHER LIST ----------------

@login_required
def teacher_list(request):

    teachers = Teacher.objects.all()

    return render(
        request,
        "teacher_list.html",
        {"teachers": teachers}
    )


# ---------------- STUDENT ID CARD PDF ----------------

@login_required
def student_id_pdf(request, id):

    # Student Find
    student = get_object_or_404(
        Student,
        id=id
    )

    if is_student(request.user) and student.user_id != request.user.id:
        messages.error(request, "You can only download your own ID card.")
        return redirect("dashboard")

    # PDF Response
    response = HttpResponse(
        content_type="application/pdf"
    )

    response[
        "Content-Disposition"
    ] = f'attachment; filename="student_{student.id}.pdf"'

    # Create PDF
    p = canvas.Canvas(response)

    # =========================
    # CARD BORDER
    # =========================

    p.setStrokeColor(colors.black)

    p.rect(
        50,
        500,
        500,
        250
    )

    # =========================
    # UNIVERSITY TITLE
    # =========================

    p.setFont(
        "Helvetica-Bold",
        18
    )

    p.drawString(
        180,
        720,
        "UNIVERSITY ID CARD"
    )

    # =========================
    # STUDENT PHOTO
    # =========================

    if student.photo:

        image_path = student.photo.path

        if os.path.exists(image_path):

            p.drawImage(
                ImageReader(image_path),
                70,
                570,
                width=100,
                height=120
            )

    # =========================
    # STUDENT DETAILS
    # =========================

    p.setFont(
        "Helvetica",
        12
    )

    p.drawString(
        200,
        670,
        f"Name: {student.name}"
    )

    p.drawString(
        200,
        645,
        f"Roll No: {student.roll}"
    )

    p.drawString(
        200,
        620,
        f"Department: {student.department}"
    )

    p.drawString(
        200,
        595,
        f"Email: {student.email}"
    )

    p.drawString(
        200,
        570,
        f"Phone: {student.phone}"
    )

    # =========================
    # FOOTER
    # =========================

    p.setFont(
        "Helvetica-Oblique",
        10
    )

    p.drawString(
        180,
        525,
        "University Management System"
    )

    # Save PDF
    p.save()

    return response


@login_required
def student_id_qr_pdf(request, id):
    student = get_object_or_404(Student, id=id)

    if is_student(request.user) and student.user_id != request.user.id:
        messages.error(request, "You can only download your own ID card.")
        return redirect("dashboard")

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="student_qr_{student.id}.pdf"'

    p = canvas.Canvas(response)
    p.setStrokeColor(colors.black)
    p.rect(50, 500, 500, 250)

    p.setFont("Helvetica-Bold", 18)
    p.drawString(170, 720, "UNIVERSITY QR ID CARD")

    p.setFont("Helvetica", 12)
    p.drawString(80, 670, f"Name: {student.name}")
    p.drawString(80, 645, f"Roll No: {student.roll}")
    p.drawString(80, 620, f"Semester: {student.semester}")
    p.drawString(80, 595, f"Department: {student.department}")
    p.drawString(80, 570, f"Phone: {student.phone or ''}")

    qr_value = f"ID:{student.id}|Roll:{student.roll}|Name:{student.name}|Semester:{student.semester}"
    qr_code = qr.QrCodeWidget(qr_value)
    bounds = qr_code.getBounds()
    width = bounds[2] - bounds[0]
    height = bounds[3] - bounds[1]
    drawing = Drawing(120, 120, transform=[120 / width, 0, 0, 120 / height, 0, 0])
    drawing.add(qr_code)
    renderPDF.draw(drawing, p, 390, 575)

    p.save()
    return response


@login_required
def fee_receipt_pdf(request, id):
    fee = get_object_or_404(Fee.objects.select_related("student"), id=id)

    if is_student(request.user) and fee.student.user_id != request.user.id:
        messages.error(request, "You can only download your own fee receipt.")
        return redirect("my_fees")

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="fee_receipt_{fee.id}.pdf"'

    p = canvas.Canvas(response)
    p.setFont("Helvetica-Bold", 18)
    p.drawString(190, 800, "FEE RECEIPT")

    p.setFont("Helvetica", 12)
    p.drawString(50, 750, f"Receipt No: {fee.id}")
    p.drawString(50, 725, f"Student: {fee.student.name}")
    p.drawString(50, 700, f"Roll No: {fee.student.roll}")
    p.drawString(50, 675, f"Amount: {fee.amount}")
    p.drawString(50, 650, f"Due Date: {fee.due_date}")
    p.drawString(50, 625, f"Status: {fee.status}")
    p.drawString(50, 590, "University Management System")

    p.save()
    return response

#---------------- RESULT PDF REPORT ----------------

@login_required
def result_pdf(request, student_id):

    # Student Find
    student = get_object_or_404(
        Student,
        id=student_id
    )
    if is_student(request.user) and student.user_id != request.user.id:
        messages.error(request, "You can only download your own result report.")
        return redirect("dashboard")
    # Student Results
    results = Result.objects.filter(
        student=student
    )

    # PDF Response
    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="result_{student.id}.pdf"'
    )

    # Create PDF
    p = canvas.Canvas(response)

    # Title
    p.setFont(
        "Helvetica-Bold",
        18
    )

    p.drawString(
        180,
        800,
        "RESULT REPORT"
    )

    # Student Information
    p.setFont(
        "Helvetica",
        12
    )

    p.drawString(
        50,
        760,
        f"Name: {student.name}"
    )

    p.drawString(
        50,
        735,
        f"Roll No: {student.roll}"
    )

    p.drawString(
        50,
        710,
        f"Department: {student.department}"
    )

    # Table Header
    y = 650

    p.setFont(
        "Helvetica-Bold",
        12
    )

    p.drawString(50, y, "Subject")
    p.drawString(250, y, "Marks")
    p.drawString(350, y, "Grade")

    y -= 30

    # Result Data
    p.setFont(
        "Helvetica",
        12
    )

    for result in results:

        p.drawString(
            50,
            y,
            str(result.subject)
        )

        p.drawString(
            250,
            y,
            str(result.marks)
        )

        p.drawString(
            350,
            y,
            result.grade()
        )

        y -= 25

    # Save PDF
    p.save()

    return response
# ---------------- EXPORT STUDENTS EXCEL ----------------

@login_required
def export_students_excel(request):

    # Create Workbook
    wb = Workbook()

    # Active Sheet
    ws = wb.active

    ws.title = "Students"

    # Heading Row
    ws.append([
        "Roll",
        "Name",
        "Age",
        "Department",
        "Email",
        "Phone"
    ])

    # Student Data
    for student in Student.objects.all():

        ws.append([
            student.roll,
            student.name,
            student.age,
            str(student.department),
            student.email,
            student.phone,
        ])

    # Response
    response = HttpResponse(
        content_type=
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response[
        "Content-Disposition"
    ] = 'attachment; filename="students.xlsx"'

    wb.save(response)

    return response


@login_required
def api_students(request):
    if not is_staff_member(request.user):
        return JsonResponse({"error": "Permission denied"}, status=403)

    data = [
        {
            "id": student.id,
            "roll": student.roll,
            "name": student.name,
            "semester": student.semester,
            "department": str(student.department) if student.department else "",
            "email": student.email,
            "phone": student.phone,
        }
        for student in Student.objects.select_related("department").order_by("roll")
    ]
    return JsonResponse({"students": data})


@login_required
def api_notices(request):
    data = [
        {
            "id": notice.id,
            "title": notice.title,
            "message": notice.message,
            "created_at": notice.created_at.isoformat(),
        }
        for notice in Notice.objects.order_by("-created_at")[:20]
    ]
    return JsonResponse({"notices": data})


@login_required
@user_passes_test(is_student)
def api_my_stats(request):
    student = get_student_for_user(request.user)
    if student is None:
        return JsonResponse({"error": "Student profile not linked"}, status=404)

    results = Result.objects.filter(student=student)
    attendance = Attendance.objects.filter(student=student)
    fees = Fee.objects.filter(student=student)
    total_attendance = attendance.count()
    present_count = attendance.filter(status="Present").count()
    average_marks = results.aggregate(Avg("marks"))["marks__avg"] or 0

    return JsonResponse(
        {
            "student": student.name,
            "roll": student.roll,
            "semester": student.semester,
            "attendance_percentage": round((present_count * 100) / total_attendance, 2)
            if total_attendance else 0,
            "average_marks": round(average_marks, 2),
            "gpa": round((average_marks / 100) * 4, 2),
            "paid_fees": fees.filter(status="Paid").count(),
            "unpaid_fees": fees.filter(status="Unpaid").count(),
        }
    )
