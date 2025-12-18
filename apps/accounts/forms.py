"""
Forms for user authentication and registration.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User, StudentProfile


class CustomUserCreationForm(UserCreationForm):
    """Form for creating new users with email validation."""
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ('email', 'username', 'first_name', 'last_name', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered.")
        return email


class StudentRegistrationForm(CustomUserCreationForm):
    """Form for student registration with profile information."""
    enrollment_number = forms.CharField(max_length=50)
    department = forms.CharField(max_length=100)
    semester = forms.IntegerField(min_value=1, max_value=8)
    
    class Meta(CustomUserCreationForm.Meta):
        fields = ('email', 'username', 'first_name', 'last_name', 
                  'enrollment_number', 'department', 'semester', 
                  'password1', 'password2')


class LoginForm(forms.Form):
    """Simple login form."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )


class StudentProfileForm(forms.ModelForm):
    """Form for updating student profile information."""
    
    class Meta:
        model = StudentProfile
        fields = ['enrollment_number', 'department', 'semester', 
                  'profile_picture', 'date_of_birth', 'address']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }


class AdminUserForm(UserChangeForm):
    """Form for admin to manage users."""
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'role', 'phone_number', 'is_active']
