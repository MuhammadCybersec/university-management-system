from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home),
    path('add/', views.add_student, name='add_student'),
    path('list/', views.student_list, name='student_list'),
    path('delete/<int:id>/', views.delete_student, name='delete_student'),
    path('edit/<int:id>/', views.edit_student, name='edit_student'),
    path('student/<int:id>/', views.student_detail, name='student_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/edit/', views.edit_my_profile, name='edit_my_profile'),
    path(
        'password-change/',
        auth_views.PasswordChangeView.as_view(
            template_name='password_change.html',
            success_url='/password-change/done/'
        ),
        name='password_change'
    ),
    path(
        'password-change/done/',
        auth_views.PasswordChangeDoneView.as_view(
            template_name='password_change_done.html'
        ),
        name='password_change_done'
    ),
    path('attendance/',views.mark_attendance,name='mark_attendance'),
    path('attendance-report/',views.attendance_report,name='attendance_report'),
    path('add-result/', views.add_result, name='add_result'),
    path('result-report/', views.result_report, name='result_report'),
    path("my-result/",views.my_result,name="my_result"),
    path("my-attendance/",views.my_attendance,name="my_attendance"),
    path("add-fee/",views.add_fee,name="add_fee"),
    path("fee-report/",views.fee_report,name="fee_report"),
    path("my-fees/",views.my_fees,name="my_fees"),
    path("add-notice/",views.add_notice,name="add_notice"),
    path("notices/",views.notice_list,name="notice_list"),
    path("notices/<int:id>/",views.notice_detail,name="notice_detail"),
    path("audit-logs/",views.audit_logs,name="audit_logs"),
    path("promote-student/<int:id>/",views.promote_student,name="promote_student"),
    path("student-id/<int:id>/",views.student_id_card,name="student_id_card"),
    # Timetable
    path("add-timetable/",views.add_timetable,name="add_timetable"),
    path("timetable/",views.timetable_list,name="timetable_list"),
    path("add-teacher/",views.add_teacher,name="add_teacher"),
    path("teachers/",views.teacher_list,name="teacher_list"),
# PDF Student Card
    path("student-id-pdf/<int:id>/",views.student_id_pdf,name="student_id_pdf"),
    path("student-id-qr-pdf/<int:id>/",views.student_id_qr_pdf,name="student_id_qr_pdf"),
    path("fee-receipt/<int:id>/",views.fee_receipt_pdf,name="fee_receipt_pdf"),
    path("export-students/",views.export_students_excel,name="export_students_excel"),
    path("result-pdf/<int:student_id>/",views.result_pdf,name="result_pdf"),
    path("api/students/",views.api_students,name="api_students"),
    path("api/notices/",views.api_notices,name="api_notices"),
    path("api/my-stats/",views.api_my_stats,name="api_my_stats"),


]
