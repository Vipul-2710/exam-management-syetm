# Development & Troubleshooting Guide

## 🛠️ Common Development Tasks

### 1. Adding a New Model Field

**Scenario**: Add `age` field to StudentProfile

```bash
# Step 1: Update model in apps/accounts/models.py
age = models.IntegerField(null=True, blank=True)

# Step 2: Create migration
python manage.py makemigrations apps.accounts

# Step 3: Review migration file (check apps/accounts/migrations/000X_*.py)
# Verify the migration is correct

# Step 4: Apply migration
python manage.py migrate

# Step 5: Update form if needed (apps/accounts/forms.py)
# Add 'age' to fields list in StudentProfileForm

# Step 6: Update admin if needed (apps/accounts/admin.py)
# Add 'age' to list_display or fieldsets
```

### 2. Creating a New View

**Scenario**: Add a new admin view to view all exams

```python
# apps/exams/views.py
@login_required
def exam_statistics(request):
    """View exam statistics and analytics."""
    if not request.user.is_admin_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    total_exams = ExamSchedule.objects.count()
    total_students_assigned = StudentProfile.objects.filter(
        exam_schedules__isnull=False
    ).distinct().count()
    
    context = {
        'total_exams': total_exams,
        'total_students': total_students_assigned,
    }
    return render(request, 'exams/admin/statistics.html', context)

# apps/exams/urls.py
# Add to admin_patterns:
path('statistics/', views.exam_statistics, name='statistics'),

# Template: templates/exams/admin/statistics.html
# Create with content
```

### 3. Adding Form Validation

**Scenario**: Validate that exam duration is not too short

```python
# apps/exams/forms.py
class ExamScheduleForm(forms.ModelForm):
    class Meta:
        model = ExamSchedule
        fields = ['question_paper', 'scheduled_date', 'start_time', 'end_time', ...]
    
    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        
        if start_time and end_time:
            duration = (datetime.combine(date.today(), end_time) - 
                       datetime.combine(date.today(), start_time)).total_seconds() / 60
            
            if duration < 15:
                raise forms.ValidationError("Exam duration must be at least 15 minutes.")
        
        return cleaned_data
```

### 4. Adding Database Indexes

**Scenario**: Improve query performance on exam results

```python
# apps/exams/models.py
class StudentExamResult(models.Model):
    # ... fields ...
    
    class Meta:
        unique_together = ('exam_schedule', 'student')
        ordering = ['-graded_at']
        indexes = [
            models.Index(fields=['exam_schedule', 'student']),
            models.Index(fields=['status']),
            models.Index(fields=['percentage']),  # New index for sorting
        ]

# Then run migrations:
python manage.py makemigrations
python manage.py migrate
```

### 5. Creating a Signal Handler

**Scenario**: Auto-create StudentProfile when new student user is created

```python
# apps/accounts/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, StudentProfile

@receiver(post_save, sender=User)
def create_student_profile(sender, instance, created, **kwargs):
    """Automatically create StudentProfile for new student users."""
    if created and instance.is_student_user:
        StudentProfile.objects.get_or_create(
            user=instance,
            defaults={
                'enrollment_number': f"STU{instance.id:06d}",
                'department': 'Unassigned',
                'semester': 1
            }
        )

# apps/accounts/apps.py
class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.accounts'
    
    def ready(self):
        import apps.accounts.signals  # Import signals when app is ready
```

---

## 🐛 Troubleshooting Common Issues

### Issue 1: "No such table: exams_examschedule"

**Cause**: Migrations not applied

**Solution**:
```bash
python manage.py migrate
python manage.py migrate --list  # Check status
```

### Issue 2: "ImportError: No module named 'apps.exams'"

**Cause**: App not registered in INSTALLED_APPS

**Solution**:
```python
# exam_system/settings.py
INSTALLED_APPS = [
    # ...
    'apps.accounts',
    'apps.exams',      # Make sure this exists
    'apps.attendance',
    'apps.reports',
]
```

### Issue 3: "AttributeError: 'NoneType' object has no attribute 'student_profile'"

**Cause**: StudentProfile doesn't exist for user (admin user created without profile)

**Solution**:
```python
# Check if profile exists
if hasattr(request.user, 'student_profile'):
    student_profile = request.user.student_profile
else:
    # Handle admin user or create profile
    pass

# Or use get_object_or_404
student_profile = get_object_or_404(StudentProfile, user=request.user)
```

### Issue 4: Exam shows but student can't take it

**Checklist**:
1. Is student assigned to exam schedule?
   ```python
   schedule.assigned_students.filter(id=student.id).exists()
   ```
2. Is current time within exam window?
   ```python
   schedule.is_exam_time()
   ```
3. Is exam status 'published'?
   ```python
   schedule.status == 'published'
   ```
4. Is student logged in?
   ```python
   request.user.is_authenticated
   ```

### Issue 5: Forms not validating correctly

**Debug**:
```python
# In view
if form.is_valid():
    # Form is valid
else:
    # Print errors
    print(form.errors)  # Shows all field errors
    print(form.non_field_errors())  # Shows non-field errors
```

### Issue 6: Static files not loading

**Debug**:
```bash
# Collect static files
python manage.py collectstatic --noinput

# Check static folder exists
ls static/  # On Windows: dir static

# Verify STATIC_URL and STATIC_ROOT in settings.py
```

---

## 📊 Testing & Debugging

### Debug Mode

```python
# apps/exams/views.py
from django.db import connection
from django.test.utils import CaptureQueriesContext

@login_required
def exam_take(request, schedule_id):
    with CaptureQueriesContext(connection) as ctx:
        # Your view code
        schedule = ExamSchedule.objects.get(pk=schedule_id)
    
    print(f"Executed {len(ctx)} database queries")
    for query in ctx:
        print(query['sql'])
```

### Using Django Shell

```bash
python manage.py shell

# Test imports
from apps.exams.models import ExamSchedule
from apps.accounts.models import StudentProfile

# Test queries
exams = ExamSchedule.objects.all()
print(exams.count())

# Test timezone
from django.utils import timezone
now = timezone.now()

# Test model methods
schedule = ExamSchedule.objects.first()
print(schedule.is_exam_time())

# Create test data
from apps.exams.models import Subject
Subject.objects.create(code='TEST101', name='Test Subject', credits=3)
```

### Running Tests

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.exams

# Run specific test class
python manage.py test apps.exams.tests.ExamScheduleTestCase

# Run with verbosity
python manage.py test -v 2

# Run and keep test database
python manage.py test --keepdb
```

---

## 🔍 Performance Optimization

### Identifying N+1 Query Problems

**Bad** (causes N+1 queries):
```python
schedules = ExamSchedule.objects.all()
for schedule in schedules:
    print(schedule.question_paper.subject.name)  # Query per iteration
```

**Good**:
```python
schedules = ExamSchedule.objects.select_related('question_paper__subject')
for schedule in schedules:
    print(schedule.question_paper.subject.name)  # No extra queries
```

### Optimizing M2M Queries

**Bad**:
```python
schedule = ExamSchedule.objects.get(pk=1)
for student in schedule.assigned_students.all():  # Query inside loop
    print(student.enrollment_number)
```

**Good**:
```python
schedule = ExamSchedule.objects.prefetch_related('assigned_students').get(pk=1)
for student in schedule.assigned_students.all():
    print(student.enrollment_number)  # No extra queries
```

### Query Analysis in View

```python
from django.db import connection

@login_required
def admin_dashboard(request):
    # ... view code ...
    
    from django.db import reset_queries
    from django.test.utils import override_settings
    
    # Enable query logging in development
    if settings.DEBUG:
        print(f"Total queries: {len(connection.queries)}")
        for query in connection.queries:
            print(f"Time: {query['time']}s - {query['sql'][:100]}")
```

---

## 📝 Logging & Monitoring

### Set up Logging

```python
# exam_system/settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': 'errors.log',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'apps': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
```

### Log in Views

```python
import logging
logger = logging.getLogger(__name__)

@login_required
def exam_take(request, schedule_id):
    try:
        schedule = ExamSchedule.objects.get(pk=schedule_id)
        logger.info(f"Student {request.user.id} accessed exam {schedule_id}")
    except ExamSchedule.DoesNotExist:
        logger.error(f"Exam schedule {schedule_id} not found")
        raise
```

---

## 🚀 Deployment Checklist

- [ ] Change `SECRET_KEY` to random value
- [ ] Set `DEBUG = False`
- [ ] Update `ALLOWED_HOSTS` with domain names
- [ ] Switch to PostgreSQL database
- [ ] Set `CSRF_COOKIE_SECURE = True`
- [ ] Set `SESSION_COOKIE_SECURE = True`
- [ ] Configure email for password reset
- [ ] Set up HTTPS certificates
- [ ] Configure backup strategy
- [ ] Set up monitoring/logging
- [ ] Run `python manage.py collectstatic`
- [ ] Run `python manage.py migrate` on production
- [ ] Set up environment variables (.env file)

---

## 📚 Useful Django Commands

```bash
# Migrations
python manage.py makemigrations
python manage.py migrate --fake-initial  # For first migration
python manage.py showmigrations

# Database
python manage.py dbshell  # Open database shell
python manage.py dumpdata > backup.json  # Backup data
python manage.py loaddata backup.json  # Restore data

# Users & Admin
python manage.py createsuperuser
python manage.py changepassword username

# Development
python manage.py runserver 0.0.0.0:8000
python manage.py shell
python manage.py check  # Validate project

# Static files
python manage.py collectstatic
python manage.py findstatic filename

# Other
python manage.py flush  # Clear database (dangerous!)
python manage.py sqlmigrate apps.exams 0001  # Show migration SQL
```

---

## 🔐 Security Checklist

- [ ] No sensitive data in templates
- [ ] Validate all user inputs
- [ ] Use `@login_required` on all views
- [ ] Check permissions (role checks)
- [ ] Escape HTML output
- [ ] Use prepared statements (Django ORM does this)
- [ ] HTTPS in production
- [ ] Secure password storage (Django's built-in)
- [ ] Protect against CSRF (Django middleware)
- [ ] Rate limiting on sensitive endpoints
- [ ] Regular security updates for dependencies

---

## 📞 Getting Help

1. **Check Django Docs**: https://docs.djangoproject.com/
2. **Django Error Messages**: Read them carefully - they usually point to the issue
3. **Check Model Docstrings**: All models have detailed documentation
4. **Review Architecture.md**: For system design questions
5. **Check MODEL_REFERENCE.md**: For model field details
6. **Run Tests**: `python manage.py test -v 2` for debugging

This guide should help resolve 90% of common issues. For complex problems, enable DEBUG mode and examine the error stack trace carefully.
