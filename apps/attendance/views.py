"""
Views for attendance management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.exams.models import ExamSchedule
from apps.accounts.models import StudentProfile
from .models import Attendance, AttendanceReport
from .forms import AttendanceForm


@login_required
def mark_attendance(request, schedule_id):
    """Mark attendance for exam."""
    if not request.user.is_admin_user:
        messages.error(request, 'Only admins can mark attendance.')
        return redirect('dashboard')
    
    schedule = get_object_or_404(ExamSchedule, pk=schedule_id)
    students = schedule.assigned_students.all()
    
    if request.method == 'POST':
        for student in students:
            attended = request.POST.get(f'student_{student.id}') == 'on'
            
            attendance, created = Attendance.objects.update_or_create(
                exam_schedule=schedule,
                student=student,
                defaults={
                    'attended': attended,
                    'marked_by': request.user,
                }
            )
        
        messages.success(request, 'Attendance marked successfully!')
        return redirect('attendance:report', schedule_id=schedule_id)
    
    context = {
        'schedule': schedule,
        'students': students,
    }
    return render(request, 'attendance/mark_attendance.html', context)


@login_required
def attendance_report(request, schedule_id):
    """View attendance report for exam."""
    if not request.user.is_admin_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    schedule = get_object_or_404(ExamSchedule, pk=schedule_id)
    attendances = Attendance.objects.filter(exam_schedule=schedule)
    
    total_students = schedule.assigned_students.count()
    present_count = attendances.filter(attended=True).count()
    absent_count = attendances.filter(attended=False).count()
    
    context = {
        'schedule': schedule,
        'attendances': attendances,
        'total_students': total_students,
        'present_count': present_count,
        'absent_count': absent_count,
    }
    return render(request, 'attendance/attendance_report.html', context)


@login_required
def student_attendance_report(request):
    """View attendance report for logged-in student."""
    if not request.user.is_student_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    attendances = Attendance.objects.filter(student=student_profile)
    
    total_exams = attendances.count()
    present_count = attendances.filter(attended=True).count()
    attendance_percentage = (present_count / total_exams * 100) if total_exams > 0 else 0
    
    context = {
        'attendances': attendances,
        'total_exams': total_exams,
        'present_count': present_count,
        'absent_count': total_exams - present_count,
        'attendance_percentage': attendance_percentage,
    }
    return render(request, 'attendance/student_attendance_report.html', context)
