import os
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError


def validate_image_file(value):
    ext = os.path.splitext(value.name)[1].lower()
    valid_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
    if ext not in valid_extensions:
        raise ValidationError('Допустимые форматы изображений: jpg, jpeg, png, bmp.')
    max_size = 2 * 1024 * 1024
    if value.size > max_size:
        raise ValidationError('Максимальный размер файла - 2 МБ.')


class CustomUser(AbstractUser):
    fio = models.CharField('ФИО', max_length=255)
    email = models.EmailField('Электронная почта', unique=True)

    REQUIRED_FIELDS = ['fio', 'email']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.fio if self.fio else self.username


class Category(models.Model):
    name = models.CharField('Название категории', max_length=150, unique=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class DesignApplication(models.Model):
    STATUS_NEW = 'new'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_DONE = 'done'

    STATUS_CHOICES = [
        (STATUS_NEW, 'Новая'),
        (STATUS_IN_PROGRESS, 'Принято в работу'),
        (STATUS_DONE, 'Выполнено'),
    ]

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='applications',
        verbose_name='ФИО заявителя'
    )
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='applications',
        verbose_name='Категория'
    )
    room_photo = models.ImageField(
        'Фотография помещения',
        upload_to='room_photos/',
        validators=[validate_image_file]
    )
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW
    )
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    admin_comment = models.TextField('Комментарий администратора', blank=True, default='')
    design_photo = models.ImageField(
        'Изображение готового дизайна',
        upload_to='design_photos/',
        blank=True,
        null=True,
        validators=[validate_image_file]
    )

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def can_be_deleted_by_user(self):
        return self.status == self.STATUS_NEW

    def __str__(self):
        return f'{self.title} [{self.get_status_display()}]'
