import re
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError

from .models import CustomUser, Category, DesignApplication


class UserRegisterForm(UserCreationForm):
    fio = forms.CharField(
        label='ФИО',
        max_length=255,
        help_text='Только кириллические буквы, пробелы и дефис.',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иванов Иван Иванович'})
    )
    username = forms.CharField(
        label='Логин',
        max_length=150,
        help_text='Только латинские буквы, цифры и дефис.',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ivan-ivanov'})
    )
    email = forms.EmailField(
        label='Электронная почта',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ivan@mail.ru'})
    )
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    password2 = forms.CharField(
        label='Повтор пароля',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    consent = forms.BooleanField(
        label='Согласие на обработку персональных данных',
        required=True,
        error_messages={'required': 'Необходимо дать согласие на обработку персональных данных.'},
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    field_order = ('fio', 'username', 'email', 'password1', 'password2', 'consent')

    class Meta:
        model = CustomUser
        fields = ('fio', 'username', 'email')

    def clean_fio(self):
        value = self.cleaned_data['fio'].strip()
        if not re.fullmatch(r'[А-ЯЁа-яё\s-]+', value):
            raise ValidationError('ФИО может содержать только кириллические буквы, пробелы и дефис.')
        return value

    def clean_username(self):
        value = self.cleaned_data['username'].strip()
        if not re.fullmatch(r'[A-Za-z0-9-]+', value):
            raise ValidationError('Логин может содержать только латинские буквы, цифры и дефис.')
        if CustomUser.objects.filter(username__iexact=value).exists():
            raise ValidationError('Пользователь с таким логином уже существует.')
        return value


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите логин'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите пароль'})
    )


class DesignApplicationForm(forms.ModelForm):
    class Meta:
        model = DesignApplication
        fields = ('title', 'description', 'category', 'room_photo')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Дизайн гостиной в стиле лофт'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Опишите пожелания по интерьеру'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'room_photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = DesignApplication
        fields = ('status', 'admin_comment', 'design_photo')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'admin_comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Укажите комментарий при статусе "Принято в работу"'
            }),
            'design_photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].choices = [
            (DesignApplication.STATUS_IN_PROGRESS, 'Принято в работу'),
            (DesignApplication.STATUS_DONE, 'Выполнено'),
        ]

    def clean(self):
        cleaned_data = super().clean()
        new_status = cleaned_data.get('status')
        comment = cleaned_data.get('admin_comment', '').strip()
        design_photo = cleaned_data.get('design_photo')

        if self.instance and self.instance.status == DesignApplication.STATUS_DONE:
            raise ValidationError('Нельзя изменить статус уже выполненной заявки.')

        if new_status == DesignApplication.STATUS_IN_PROGRESS and not comment:
            self.add_error('admin_comment', 'Для перевода заявки в статус "Принято в работу" необходимо указать комментарий.')

        if new_status == DesignApplication.STATUS_DONE and not design_photo:
            self.add_error('design_photo', 'Для перевода заявки в статус "Выполнено" необходимо прикрепить изображение готового дизайна.')

        return cleaned_data


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name',)
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название категории'})
        }
