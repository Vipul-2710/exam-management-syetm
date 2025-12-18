# Django Exam Management System - Architecture & Conventions

## 🏗️ Architecture Overview

This is a **multi-app Django project** implementing a **role-based exam management system** with clear separation between admin and student portals.

### Core Architecture Pattern
- **App-based modular design**: Four independent apps (accounts, exams, attendance, reports) each with models, views, forms
- **Role-based access control**: Custom User model with `role` field ('admin' or 'student')
- **Function-based views with decorators**: Login checks via `@login_required`, role checks inline
- **Many-to-Many relationships**: ExamSchedule ↔ StudentProfile (flex assignment)

## 📊 Data Flow Architecture

```
User Registration
├─ Extends AbstractUser (role field)
└─ StudentProfile (1:1 relationship)

Admin Creates Exam
├─ Creates Subject
├─ Creates Questions (MCQ/Descriptive type)
├─ Creates QuestionPaper (multi-question)
└─ Creates ExamSchedule (assigns StudentProfile many-to-many)

Student Takes Exam
├─ Assigned to ExamSchedule
├─ Answers Questions → StudentExamResponse (per question)
└─ Generates StudentExamResult (aggregated)

Tracking
├─ Attendance (per exam schedule)
├─ ProjectReport (submissions)
└─ StudentReport (aggregated performance)
```

## 🔑 Critical Developer Workflows

### Setup & Running
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations && python manage.py migrate
python manage.py createsuperuser
python manage.py runserver  # localhost:8000
```

### Adding New Feature
1. Create model in `apps/*/models.py` with docstrings explaining fields & relationships
2. Create form in `apps/*/forms.py` (ModelForm or custom validation)
3. Create view function with `@login_required` + role check in `apps/*/views.py`
4. Add URL pattern in `apps/*/urls.py`
5. Register in `apps/*/admin.py` for admin interface
6. Create template in `templates/*/`

### Database Changes
```bash
python manage.py makemigrations apps.exams  # specific app
python manage.py migrate
```

### Testing Admin/Student Flows
- Admin: `/admin/` with superuser credentials
- Student: Register at `/accounts/register/`, login
- Test exam taking: Must be scheduled date/time window

## 🎯 Project-Specific Patterns

### 1. **Role-Based Authorization**
Every view checks role explicitly:
```python
@login_required
def admin_only_view(request):
    if not request.user.is_admin_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    # Admin logic
```
**Properties used**: `user.is_admin_user`, `user.is_student_user` (custom properties on User model)

### 2. **User Model Extension**
Extends `AbstractUser` with a `role` field instead of separate is_admin/is_staff:
```python
# accounts/models.py
class User(AbstractUser):
    ROLE_CHOICES = (('admin', 'Admin'), ('student', 'Student'))
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
```

### 3. **StudentProfile as Extension**
One-to-One relationship links User to student-specific data:
- Stores: enrollment_number, department, semester, profile_picture
- Accessed via: `user.student_profile` (reverse relation)

### 4. **Question Polymorphism**
Single Question model supports both types with conditional fields:
```python
# question_type: 'mcq' or 'descriptive'
# MCQ: uses option_a/b/c/d, correct_answer
# Descriptive: ignores options
```
**Validation**: `is_valid_mcq()` method ensures MCQ fields populated

### 5. **Exam Scheduling with Assignment**
ExamSchedule uses Many-to-Many to StudentProfile:
- Flexibility: Can assign any subset of students to any exam
- Time window: Check via `is_exam_time()` before allowing access

### 6. **Exam Response Model**
Separate StudentExamResponse for each answer:
- **Unique constraint**: (exam_schedule, student, question) prevents duplicate responses
- **Supports both question types**: MCQ or descriptive text in `student_answer` field
- **Lazy grading**: `marks_obtained` nullable for manual grading

### 7. **Report Aggregation**
Two-level report structure:
- **StudentExamResult**: Per-exam aggregate (auto-created after exam)
- **StudentReport**: Overall performance (weighted: exams 60%, projects 25%, attendance 15%)

## 🗂️ File Organization Conventions

**Per-app structure** (same for all 4 apps):
```
apps/exams/
├── models.py       # All models for this domain
├── views.py        # All views (admin + student separated by naming)
├── forms.py        # ModelForms + custom validation
├── urls.py         # URL patterns with namespace
├── admin.py        # Django admin registration
└── apps.py         # App config
```

**Naming conventions**:
- Views: `<entity>_<action>()` (e.g., `subject_create()`, `exam_take()`)
- Admin views: prefix with `admin_` (e.g., `admin_dashboard()`)
- Student views: prefix with `student_` (e.g., `student_dashboard()`)
- Templates: `templates/<app>/<role>/<entity>_<action>.html`

## 🔄 Exam Flow - Complete Example

**Admin perspective**:
1. Creates Subject "Python 101"
2. Adds 10 Questions (mix of MCQ/descriptive)
3. Creates QuestionPaper combining those 10 questions
4. Creates ExamSchedule for date/time, assigns 30 StudentProfile records
5. On exam day, marks Attendance via `/attendance/mark/<schedule_id>/`

**Student perspective** (enrolled_number 2024001):
1. Sees schedule in `/exams/student/dashboard/`
2. At exam time, clicks "Take Exam" → `/exams/student/<schedule_id>/take/`
3. For each question, provides answer → stored in StudentExamResponse
4. Submits exam → StudentExamResult created with score
5. Views result at `/exams/student/<schedule_id>/result/`

**Auto-grading MCQ**: If system auto-grades, compare StudentExamResponse.student_answer to Question.correct_answer

## 🔗 Cross-App Communication

- **accounts ↔ exams**: User/StudentProfile referenced in ExamSchedule, StudentExamResponse
- **exams ↔ attendance**: Attendance FK to ExamSchedule
- **exams ↔ reports**: StudentExamResult, ProjectReport FK to StudentProfile
- **No circular imports**: Views import models directly, models don't import views

## 📝 Model Design Principles

1. **ForeignKey for 1-to-many**: CreatedBy→User on Questions/Papers
2. **ManyToMany for flexibility**: ExamSchedule↔StudentProfile (any exam to any students)
3. **Unique constraints**: (exam_schedule, student, question) on responses
4. **Indexes on**: Frequently filtered fields (date, status, role, enrollment_number)
5. **Nullable = optional**: `marks_obtained=null` means "not yet graded"

## 🧪 Testing Checklists

**Admin features**:
- [ ] Create subject with code/name/credits
- [ ] Create MCQ (validate all 4 options required)
- [ ] Create descriptive question
- [ ] Create paper, add questions, set time/marks
- [ ] Schedule exam, assign students
- [ ] Mark attendance (✓/✗ for each student)
- [ ] View attendance report by schedule
- [ ] View project reports, grade them

**Student features**:
- [ ] Register with enrollment number
- [ ] Login/logout
- [ ] View dashboard → see assigned exams
- [ ] Take exam only during time window
- [ ] Submit answers (MCQ, descriptive)
- [ ] View result immediately (for auto-graded) or pending
- [ ] Download attendance report
- [ ] View project submissions

## ⚠️ Common Pitfalls

1. **Forgetting role check**: Every admin feature needs `if not request.user.is_admin_user:`
2. **Exam time validation**: Only allow `/take/` during `ExamSchedule.is_exam_time()`
3. **Many-to-many cascade**: Students assigned to schedule aren't auto-removed if schedule deleted
4. **Missing app registration**: New app must be added to INSTALLED_APPS in settings
5. **StudentProfile not created**: On admin user creation, don't create StudentProfile (only for students)

## 📚 Key Files to Reference

| Task | File |
|------|------|
| Add new field to User | `apps/accounts/models.py` - User class |
| Change exam logic | `apps/exams/models.py` - ExamSchedule, Question models |
| Add admin endpoint | `apps/exams/views.py` - Create new view, add to urls |
| Fix authentication | `apps/accounts/views.py` - Login/role check patterns |
| Add attendance feature | `apps/attendance/models.py` + views + urls |
| Understand data flow | `README.md` - Data Models Relationships section |

## 🚀 Performance Considerations

- **Indexes**: Database indexes on frequently filtered fields prevent slow queries
- **Select_related**: When adding new features, use `.select_related()` for FK traversal
- **Prefetch_related**: Use for ManyToMany to avoid N+1 queries
- **Pagination**: REST_FRAMEWORK configured with 10 items/page default

## 🔐 Security Notes

- **CSRF protection**: Built-in via Django middleware
- **Password validation**: Django's built-in validators + custom rules in forms
- **File uploads**: Only PDF/Doc/ZIP allowed in ProjectReport (validation in model)
- **Authorization**: All view functions must validate role, not just rely on @login_required
