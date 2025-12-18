# Architecture & Design Document

## System Overview

Django Exam Management System is a web-based examination platform with dual-role access control. The system separates concerns into four specialized Django apps, each handling a specific domain.

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────┐
│          Web Application (Django)                   │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐  ┌──────────────┐                │
│  │ Admin Portal │  │Student Portal│                │
│  │              │  │              │                │
│  │ • Subjects   │  │ • Dashboard  │                │
│  │ • Questions  │  │ • Take Exam  │                │
│  │ • Papers     │  │ • Results    │                │
│  │ • Schedules  │  │ • Reports    │                │
│  └──────────────┘  └──────────────┘                │
│                                                     │
├─────────────────────────────────────────────────────┤
│ Authentication & Authorization (accounts app)      │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │  Exam Management (exams app)                  │ │
│  │  • Subjects, Questions, Papers, Schedules    │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │  Attendance Tracking (attendance app)         │ │
│  │  • Mark & Report attendance                   │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │  Reports & Analytics (reports app)            │ │
│  │  • Project reports, Performance metrics       │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
├─────────────────────────────────────────────────────┤
│           SQLite Database                           │
├─────────────────────────────────────────────────────┤
│                                                     │
│  • Users & Profiles                               │
│  • Exam Data (subjects, questions, schedules)     │
│  • Student Responses & Results                    │
│  • Attendance & Reports                           │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## 📦 App Responsibilities

### 1. **accounts** - User Management & Authentication
**Purpose**: Handles user registration, authentication, and role-based access

**Models**:
- `User` - Extended AbstractUser with role-based system
- `StudentProfile` - One-to-one extension for student-specific data

**Key Features**:
- Dual-role system: Admin and Student
- Custom user properties: `is_admin_user`, `is_student_user`
- Student enrollment tracking
- Profile management

**URL Namespace**: `accounts:`

### 2. **exams** - Exam Management & Delivery
**Purpose**: Core exam functionality - creation, scheduling, and taking exams

**Models**:
- `Subject` - Academic subjects/courses
- `Question` - Individual questions (MCQ/Descriptive)
- `QuestionPaper` - Collections of questions
- `ExamSchedule` - Exam scheduling with student assignment
- `StudentExamResponse` - Individual student answers
- `StudentExamResult` - Aggregated exam results

**Key Features**:
- Question polymorphism (MCQ & Descriptive support)
- Flexible exam scheduling
- Time-based exam access control
- Many-to-many student assignment
- Lazy grading for descriptive questions

**URL Namespaces**:
- `exams:admin:` - Admin exam management
- `exams:student:` - Student exam taking

### 3. **attendance** - Attendance Tracking
**Purpose**: Manages exam attendance records and generates attendance reports

**Models**:
- `Attendance` - Per-exam attendance records
- `AttendanceReport` - Aggregated attendance statistics

**Key Features**:
- Per-exam attendance marking
- Check-in/check-out timestamps
- Attendance percentage calculation
- Admin and student views

**URL Namespace**: `attendance:`

### 4. **reports** - Project Reports & Analytics
**Purpose**: Manages project submissions and generates performance reports

**Models**:
- `ProjectReport` - Student project submissions
- `StudentReport` - Overall performance aggregation

**Key Features**:
- Project submission tracking
- Grading interface
- File upload validation
- Weighted performance calculation (Exams 60% + Projects 25% + Attendance 15%)

**URL Namespace**: `reports:`

---

## 🔄 Data Flow Patterns

### Exam Creation Flow
```
Admin creates Subject
    ↓
Admin adds Questions to Subject
    ↓
Admin creates QuestionPaper (selects questions)
    ↓
Admin creates ExamSchedule (links paper to schedule)
    ↓
Admin assigns StudentProfiles to schedule
    ↓
Exam goes live
```

### Exam Taking Flow
```
Student logs in → Dashboard shows assigned exams
    ↓
Student checks if current time is within exam window
    ↓
Student enters exam → Form generated with questions
    ↓
For each question:
    - MCQ: Select option (stored as a/b/c/d)
    - Descriptive: Write answer (stored as text)
    ↓
Student submits exam
    ↓
StudentExamResponse records created for each answer
    ↓
StudentExamResult created with calculated score
    ↓
Student views result
```

### Grading Flow
```
Auto-grading (MCQ):
    - Compare StudentExamResponse.student_answer
    - With Question.correct_answer
    - Auto-calculate marks

Manual grading (Descriptive):
    - Admin reviews StudentExamResponse
    - Manually enters marks_obtained
    - Updates StudentExamResult score
```

---

## 🗄️ Database Schema

### Key Relationships

**1:1 Relationships**
- `User` ↔ `StudentProfile`
- `StudentProfile` ↔ `StudentReport`
- `StudentProfile` ↔ `AttendanceReport`

**1:N Relationships**
- `Subject` → `Question` (many questions per subject)
- `Subject` → `QuestionPaper` (many papers per subject)
- `User` → `Question` (created_by field)
- `QuestionPaper` → `ExamSchedule`
- `ExamSchedule` → `StudentExamResponse`
- `ExamSchedule` → `StudentExamResult`
- `ExamSchedule` → `Attendance`
- `StudentProfile` → `ProjectReport`
- `StudentProfile` → `Attendance`

**M:N Relationships**
- `QuestionPaper` ↔ `Question` (many questions in paper, question used in multiple papers)
- `ExamSchedule` ↔ `StudentProfile` (flexible student assignment)

### Database Indexes
```python
# accounts.User
Index(fields=['email'])
Index(fields=['role'])

# accounts.StudentProfile
Index(fields=['enrollment_number'])
Index(fields=['department'])

# exams.Question
Index(fields=['subject', 'question_type'])

# exams.ExamSchedule
Index(fields=['scheduled_date', 'status'])

# exams.StudentExamResponse
Index(fields=['exam_schedule', 'student'])

# exams.StudentExamResult
Index(fields=['exam_schedule', 'student'])
Index(fields=['status'])

# attendance.Attendance
Index(fields=['exam_schedule', 'attended'])

# reports.ProjectReport
Index(fields=['student', 'status'])
```

---

## 🔐 Authorization & Access Control

### Admin Access Pattern
```python
@login_required
def admin_view(request):
    if not request.user.is_admin_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    # Admin-only logic
```

### Student Access Pattern
```python
@login_required
def student_view(request):
    if not request.user.is_student_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    student_profile = StudentProfile.objects.get(user=request.user)
    # Student-specific logic
```

### Resource-Level Access
```python
# Ensure student can only access their own exam
if exam_schedule.assigned_students.filter(id=student_profile.id).exists():
    # Allow access
else:
    # Deny access
```

---

## 🎨 View Organization

### Admin Views (exam/views.py)
- `admin_dashboard()` - Overview and statistics
- `subject_*()` - CRUD operations on subjects
- `question_*()` - CRUD operations on questions
- `paper_*()` - CRUD operations on papers
- `schedule_*()` - Exam scheduling and management

### Student Views (exam/views.py)
- `student_dashboard()` - Shows assigned exams
- `exam_take()` - Exam interface
- `exam_result()` - Result display
- `exam_history()` - Past exams

### URL Routing (exams/urls.py)
```python
# Namespace structure
path('admin/', include((admin_patterns, 'admin')))
path('student/', include((student_patterns, 'student')))

# Usage in templates/redirects
reverse('exams:admin:dashboard')
reverse('exams:student:dashboard')
```

---

## 📝 Form Patterns

### ModelForm with Validation
```python
class QuestionForm(forms.ModelForm):
    def clean(self):
        # Custom validation for MCQ
        if question_type == 'mcq':
            # Ensure all options present
            # Ensure correct_answer selected
        return cleaned_data
```

### Dynamic Forms
```python
class StudentExamAnswerForm(forms.Form):
    def __init__(self, questions, *args, **kwargs):
        # Build form fields based on question type
        # MCQ → RadioSelect
        # Descriptive → Textarea
```

---

## 🚀 Scalability Considerations

### Current Limitations
- SQLite (development only)
- Single-server deployment
- No caching layer

### For Production
1. **Database**: Switch to PostgreSQL or MySQL
2. **Caching**: Add Redis for session & query caching
3. **Background Jobs**: Celery for async grading
4. **Load Balancing**: Multiple app servers behind load balancer
5. **CDN**: For static files and media
6. **Monitoring**: Logging and performance tracking

### Query Optimization
```python
# Use select_related for ForeignKey
exams = ExamSchedule.objects.select_related('question_paper__subject')

# Use prefetch_related for ManyToMany
schedules = ExamSchedule.objects.prefetch_related('assigned_students')

# Use only() to reduce fields fetched
students = StudentProfile.objects.only('id', 'enrollment_number')
```

---

## 📊 Performance Metrics

### Load Test Recommendations
- 100 concurrent users taking exams
- 1000+ questions in database
- 500+ students per exam
- Response time target: < 500ms for exam interface

### Monitoring
- Database query count and time
- View response times
- Memory usage during exams
- File upload performance

---

## 🔄 Extension Points

### Adding New Question Type
1. Add choice in `Question.QUESTION_TYPES`
2. Update `QuestionForm` validation
3. Update `StudentExamAnswerForm` for new input type
4. Update `admin/question_form.html` template

### Adding Auto-Grading
1. Create `GradingService` class
2. Implement `auto_grade()` method
3. Call after exam submission
4. Update `StudentExamResult` with calculated score

### Adding Email Notifications
1. Create `notification` app with `EmailService`
2. Add signal handlers for exam schedule creation
3. Send email on: exam scheduled, exam starts, result published

---

## 📚 Development Standards

### Code Style
- PEP 8 compliance
- Docstrings on all models and complex functions
- Type hints in function signatures (optional)
- Meaningful variable names

### Model Documentation
```python
class ExamSchedule(models.Model):
    """
    ExamSchedule model - detailed docstring
    
    Fields:
        - field1: Description
    
    Relationships:
        - FK to Model
    """
```

### Testing
- Unit tests for models (validation, methods)
- Integration tests for views (permissions, workflows)
- Test coverage target: 80%+

---

## 🔗 External Dependencies

See [requirements.txt](../requirements.txt):
- Django 4.2 - Web framework
- djangorestframework - REST API support
- django-filter - QuerySet filtering
- Pillow - Image handling
- python-dateutil - Date utilities

---

## 📖 Reference Implementation Files

| Goal | File(s) |
|------|---------|
| Add new model | `apps/exams/models.py` - Study ExamSchedule |
| Implement view | `apps/exams/views.py` - Study admin_dashboard() |
| Create form | `apps/exams/forms.py` - Study QuestionPaperForm |
| Setup URLs | `apps/exams/urls.py` - URL namespacing pattern |
| Register admin | `apps/exams/admin.py` - Model admin configuration |
| Authorization | `apps/accounts/views.py` - Role checking patterns |

This document provides the foundation for understanding and extending the system.
