from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Student


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]



class StudentForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=False)
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)

    class Meta:
        model = Student
        fields = ['username', 'email', 'first_name', 'last_name', 'student_id', 'phone_number', 'address', 'enrollment_date']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        user = getattr(self.instance, 'user', None)
        if user:
            self.fields['username'].initial = user.username
            self.fields['email'].initial = user.email
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name

    def save(self, commit=True):
        student = super().save(commit=False)
        user = getattr(student, 'user', None)


        if not user:
            from django.contrib.auth.models import User
            user = User(username=self.cleaned_data['username'])
            student.user = user


        user.username = self.cleaned_data['username']
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']

        if commit:
            user.save()
            student.save()
        return student


class EditProfileForm(forms.ModelForm):

    password = forms.CharField(widget=forms.PasswordInput(), required=False, help_text="Leave blank to keep current password.")

    phone_number = forms.CharField(required=False)
    address = forms.CharField(widget=forms.Textarea, required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'password']

    def __init__(self, *args, **kwargs):
        student = kwargs.pop('student', None)
        super().__init__(*args, **kwargs)
        if student:
            self.fields['phone_number'].initial = student.phone_number
            self.fields['address'].initial = student.address

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
            student = Student.objects.get(user=user)
            student.phone_number = self.cleaned_data['phone_number']
            student.address = self.cleaned_data['address']
            student.save()
        return user