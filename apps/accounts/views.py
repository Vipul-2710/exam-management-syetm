"""
Views for user authentication and profile management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from .models import User, StudentProfile
from .forms import (
    CustomUserCreationForm, StudentRegistrationForm, 
    LoginForm, StudentProfileForm
)


def register_view(request):
    """
    User registration view - allows both admin and student registration.
    
    GET: Display registration form
    POST: Process registration form
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        role = request.POST.get('role', 'student')
        
        if role == 'admin':
            form = CustomUserCreationForm(request.POST)
            if form.is_valid():
                user = form.save(commit=False)
                user.role = 'admin'
                user.save()
                messages.success(request, 'Admin account created successfully!')
                return redirect('login')
        else:
            form = StudentRegistrationForm(request.POST)
            if form.is_valid():
                user = form.save(commit=False)
                user.role = 'student'
                user.save()
                
                # Create StudentProfile
                StudentProfile.objects.create(
                    user=user,
                    enrollment_number=form.cleaned_data['enrollment_number'],
                    department=form.cleaned_data['department'],
                    semester=form.cleaned_data['semester']
                )
                
                messages.success(request, 'Student account created successfully!')
                return redirect('login')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """
    User login view - authenticates user and redirects to dashboard.
    
    GET: Display login form
    POST: Process login
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Log out user and redirect to login page."""
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('login')


@login_required
def dashboard_view(request):
    """
    Main dashboard view - redirects to role-specific dashboard.
    
    - Admin: Admin portal
    - Student: Student portal
    """
    if request.user.is_admin_user:
        return redirect('admin:dashboard')
    elif request.user.is_student_user:
        return redirect('student:dashboard')
    
    return render(request, 'accounts/dashboard.html')


@login_required
def profile_view(request):
    """Display user profile information."""
    if request.user.is_student_user:
        student_profile = get_object_or_404(StudentProfile, user=request.user)
        return render(request, 'accounts/student_profile.html', 
                     {'student_profile': student_profile})
    
    return render(request, 'accounts/profile.html')


@login_required
def profile_update_view(request):
    """Update student profile information."""
    if not request.user.is_student_user:
        messages.error(request, 'Only students can update their profile.')
        return redirect('dashboard')
    
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=student_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = StudentProfileForm(instance=student_profile)
    
    return render(request, 'accounts/profile_update.html', {'form': form})
