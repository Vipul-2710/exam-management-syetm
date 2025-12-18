# Django Exam Management System

A comprehensive Django-based Exam Management System with role-based access control for admins and students.

## 🚀 Features

### Admin Portal
- Create, update, delete subjects
- Create question papers with MCQ and descriptive questions
- Schedule exams with date, time, and duration
- Assign students to exams
- Mark student attendance
- Upload and manage project reports
- View analytics and reports

### Student Portal
- Register and login
- View exam schedule
- Take exams online
- View exam results
- View attendance reports
- Submit project reports
- Download performance reports

## 📋 Project Structure

```
exam_system/
│
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
│
├── exam_system/              # Project settings
│   ├── settings.py          # Django configuration
│   ├── urls.py              # Main URL routing
│   ├── wsgi.py              # WSGI configuration
│   └── __init__.py
│
├── apps/                     # Django applications
│   │
│   ├── accounts/            # User authentication
│   │   ├── models.py       # User, StudentProfile
│   │   ├── views.py        # Auth views
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── admin.py
│   │   └── apps.py
│   │
│   ├── exams/              # Exam management
│   │   ├── models.py       # Subject, Question, QuestionPaper, ExamSchedule
│   │   ├── views.py        # Admin & student exam views
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── admin.py
│   │   └── apps.py
│   │
│   ├── attendance/         # Attendance tracking
│   │   ├── models.py       # Attendance, AttendanceReport
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── admin.py
│   │   └── apps.py
│   │
│   └── reports/            # Reports & analytics
│       ├── models.py       # ProjectReport, StudentReport
│       ├── views.py
│       ├── urls.py
│       ├── forms.py
│       ├── admin.py
│       └── apps.py
│
├── templates/              # HTML templates
│   ├── base.html
│   ├── accounts/
│   ├── exams/
│   │   ├── admin/
│   │   └── student/
│   ├── attendance/
│   └── reports/
│
└── static/                 # Static files (CSS, JS, images)
    ├── css/
    └── js/
```

## 🏗️ Data Models Relationships

### User Authentication
- **User** (extends AbstractUser)
  - role: 'admin' or 'student'
  - One-to-One → StudentProfile

- **StudentProfile**
  - enrollment_number (unique)
  - department, semester
  - Many-to-Many → ExamSchedule (assigned exams)

### Exam Management
- **Subject**
  - One-to-Many → Question
  - One-to-Many → QuestionPaper

- **Question**
  - Supports MCQ and descriptive types
  - Many-to-Many → QuestionPaper (through)

- **QuestionPaper**
  - Foreign Key → Subject
  - Many-to-Many → Question
  - One-to-Many → ExamSchedule

- **ExamSchedule**
  - Foreign Key → QuestionPaper
  - Many-to-Many → StudentProfile (assigned_students)
  - One-to-Many → StudentExamResponse
  - One-to-Many → StudentExamResult

- **StudentExamResponse**
  - Stores individual question answers
  - Foreign Keys → ExamSchedule, StudentProfile, Question

- **StudentExamResult**
  - Aggregated exam results
  - Foreign Keys → ExamSchedule, StudentProfile

### Attendance Tracking
- **Attendance**
  - Foreign Keys → ExamSchedule, StudentProfile
  - Tracks presence/absence for each exam

- **AttendanceReport**
  - One-to-One → StudentProfile
  - Aggregated attendance stats

### Reports
- **ProjectReport**
  - Foreign Key → StudentProfile
  - Tracks project submissions and grades

- **StudentReport**
  - One-to-One → StudentProfile
  - Overall performance metrics

## 🔄 Application Workflows

### Admin Workflow

1. **Create Subject**
   - Navigate to: Subjects → Create
   - Enter: Code, Name, Credits
   - Save

2. **Create Questions**
   - Navigate to: Questions → Create
   - Select Subject
   - Choose Type: MCQ or Descriptive
   - For MCQ: Provide 4 options and mark correct answer
   - For Descriptive: Just enter question and marks
   - Save

3. **Create Question Paper**
   - Navigate to: Papers → Create
   - Select Subject and Questions
   - Set duration and passing marks
   - Save

4. **Schedule Exam**
   - Navigate to: Schedules → Create
   - Select Question Paper
   - Set Date and Time
   - Assign Students
   - Publish

5. **Mark Attendance**
   - Navigate to: Exams → Mark Attendance
   - Select Exam
   - Check presence for each student
   - Save

### Student Workflow

1. **Register**
   - Click "Register" as Student
   - Enter: Email, Username, Name, Enrollment, Department, Semester
   - Password
   - Submit

2. **Login**
   - Enter credentials
   - Dashboard shows assigned exams

3. **Take Exam**
   - Click on exam during scheduled time
   - Answer questions (MCQ or descriptive)
   - Submit

4. **View Results**
   - Results page shows score and status
   - Can view detailed answers

5. **View Reports**
   - Attendance Report: Shows presence in each exam
   - Performance Report: Overall statistics

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8+
- pip
- virtualenv

### Installation

1. **Create Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Run Migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

4. **Create Superuser**
```bash
python manage.py createsuperuser
```

5. **Run Server**
```bash
python manage.py runserver
```

Access the application at: `http://localhost:8000`

Admin panel: `http://localhost:8000/admin`

## 📚 URL Routing

### Authentication
- `/accounts/register/` - Registration
- `/accounts/login/` - Login
- `/accounts/logout/` - Logout
- `/accounts/profile/` - View Profile
- `/accounts/profile/update/` - Update Profile

### Admin Exams
- `/exams/admin/dashboard/` - Admin dashboard
- `/exams/admin/subjects/` - Subject management
- `/exams/admin/questions/` - Question management
- `/exams/admin/papers/` - Question papers
- `/exams/admin/schedules/` - Exam schedules

### Student Exams
- `/exams/student/dashboard/` - Student dashboard
- `/exams/student/<id>/take/` - Take exam
- `/exams/student/<id>/result/` - View result
- `/exams/student/history/` - Exam history

### Attendance
- `/attendance/mark/<id>/` - Mark attendance
- `/attendance/report/<id>/` - Attendance report
- `/attendance/student-report/` - Student attendance

### Reports
- `/reports/admin/projects/` - Project management
- `/reports/student/projects/` - Student projects
- `/reports/student/performance/` - Performance report

## 🔐 Authentication & Authorization

**Role-Based Access Control:**
- **Admin Role:**
  - Full access to admin portal
  - Can create subjects, questions, papers
  - Can schedule exams and mark attendance
  - Can grade projects

- **Student Role:**
  - Access to own exams and reports
  - Cannot access admin features
  - Can submit project reports
  - View own attendance and results

**Protection:**
- `@login_required` decorator on all views
- Role checks with `is_admin_user` and `is_student_user` properties
- Inline authorization checks in views

## 🗄️ Database Design

**Indexes for Performance:**
- User table indexed by email, role
- StudentProfile indexed by enrollment_number, department
- Question indexed by subject, type
- ExamSchedule indexed by date, status
- Attendance indexed by schedule, status
- Results indexed by schedule, student, status

**Unique Constraints:**
- User: unique email, username
- StudentProfile: unique enrollment_number
- StudentExamResponse: unique (schedule, student, question)
- StudentExamResult: unique (schedule, student)
- Attendance: unique (schedule, student)

## 🧪 Testing Workflow

### Test Admin Portal
1. Create superuser and login at `/admin`
2. Create a subject
3. Create MCQ questions
4. Create question paper
5. Schedule exam for a student
6. Test exam taking as student

### Test Student Portal
1. Register as student
2. Login
3. View assigned exams
4. Take exam during scheduled time
5. View results and reports

## 📝 Best Practices Implemented

✅ **Models:**
- Extended AbstractUser for custom User model
- Proper ForeignKey and ManyToMany relationships
- Database indexes on frequently queried fields
- Unique constraints where necessary

✅ **Views:**
- Class-based and function-based views
- Login required decorators
- Role-based access control
- Proper error handling with messages

✅ **Forms:**
- Django ModelForm for database models
- Custom validation for MCQ questions
- Dynamic form generation for exams

✅ **Security:**
- Django's built-in authentication
- CSRF protection
- Password validation
- Role-based authorization

✅ **Code Organization:**
- Modular app structure
- Separation of concerns
- DRY principle
- Clear naming conventions

## 🚀 Future Enhancements

- Email notifications for exam schedules
- Exam analytics dashboard
- Download exam results as PDF
- Bulk student import via CSV
- API endpoints for mobile app
- Real-time exam notifications
- Advanced reporting with charts
- Student progress tracking

## 📄 License

This project is open source and available under the MIT License.

## 👥 Support

For issues or questions, please create an issue in the repository.
"# exam-management-syetm" 
