from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator, EmailValidator
from django.core.exceptions import ValidationError
from django.conf import settings
from .models import Profile, Item, Category


class CollegeEmailValidator:
    """Custom validator for college email format."""
    pattern = settings.COLLEGE_EMAIL_PATTERN
    regex_validator = RegexValidator(
        regex=pattern,
        message='Email must be in format: YYDEPTCNR@karpagamtech.ac.in'
    )
    email_validator = EmailValidator()

    def __call__(self, value):
        # First check standard email format
        self.email_validator(value)
        # Then check college-specific pattern
        self.regex_validator(value)


class SignUpForm(UserCreationForm):
    """Registration form with college email validation."""
    email = forms.EmailField(
        required=True,
        validators=[CollegeEmailValidator()],
        help_text='Format: YYDEPTCNR@karpagamtech.ac.in'
    )
    year_joined = forms.IntegerField(
        required=True,
        min_value=2000,
        max_value=2100,
        help_text='Year of joining (e.g., 2022)'
    )
    dept = forms.ChoiceField(
        choices=Profile._meta.get_field('dept').choices,
        required=True
    )
    section = forms.ChoiceField(
        choices=Profile._meta.get_field('section').choices,
        required=True
    )
    roll = forms.CharField(
        max_length=10,
        required=True,
        help_text='Roll number'
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'year_joined', 'dept', 'section', 'roll')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Create profile
            Profile.objects.create(
                user=user,
                year_joined=self.cleaned_data['year_joined'],
                dept=self.cleaned_data['dept'],
                section=self.cleaned_data['section'],
                roll=self.cleaned_data['roll']
            )
        return user


class CategoryForm(forms.ModelForm):
    """Form for creating/editing categories."""
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ItemForm(forms.ModelForm):
    """Form for creating/editing items."""
    class Meta:
        model = Item
        fields = ['title', 'description', 'price', 'listing_type', 'category', 'condition', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'listing_type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'condition': forms.Select(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control-file'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.all().order_by('name')


class ProfileUpdateForm(forms.ModelForm):
    """Form for updating user profile."""
    class Meta:
        model = Profile
        fields = ['year_joined', 'dept', 'section', 'roll', 'upi_id']
        widgets = {
            'year_joined': forms.NumberInput(attrs={'class': 'form-control'}),
            'dept': forms.Select(attrs={'class': 'form-control'}),
            'section': forms.Select(attrs={'class': 'form-control'}),
            'roll': forms.TextInput(attrs={'class': 'form-control'}),
            'upi_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'username@paytm or username@ybl'}),
        }
