"""
URL configuration for attendance app.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('mark/<int:schedule_id>/', views.mark_attendance, name='mark'),
    path('report/<int:schedule_id>/', views.attendance_report, name='report'),
    path('student-report/', views.student_attendance_report, name='student_report'),
]
