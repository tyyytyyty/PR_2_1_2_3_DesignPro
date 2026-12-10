from io import BytesIO
from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from .models import CustomUser, Category, DesignApplication


def create_test_image(name='test.png'):
    buf = BytesIO()
    Image.new('RGB', (100, 100), color=(73, 109, 137)).save(buf, format='PNG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/png')


class DesignProTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='client-1',
            fio='Петров Пётр Петрович',
            email='petr@example.com',
            password='password123',
        )
        self.admin = CustomUser.objects.create_superuser(
            username='admin',
            fio='Администратор Системы',
            email='admin@example.com',
            password='adminpassword123',
        )
        self.cat = Category.objects.create(name='3D-дизайн')

    def test_guest_can_register_with_valid_data(self):
        resp = self.client.post(reverse('register'), {
            'fio': 'Сидоров Алексей Иванович',
            'username': 'sidorov-1',
            'email': 'sidorov@example.com',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
            'consent': 'on',
        })
        self.assertRedirects(resp, reverse('profile'))
        self.assertTrue(CustomUser.objects.filter(username='sidorov-1', fio='Сидоров Алексей Иванович').exists())

    def test_guest_homepage_shows_max_4_done_and_in_progress_count(self):
        for i in range(5):
            DesignApplication.objects.create(
                user=self.user, title=f'Готовый проект {i}', description='Описание',
                category=self.cat, room_photo=create_test_image(f'r{i}.png'),
                status=DesignApplication.STATUS_DONE,
            )
        DesignApplication.objects.create(
            user=self.user, title='Проект в работе', description='Описание',
            category=self.cat, room_photo=create_test_image('w.png'),
            status=DesignApplication.STATUS_IN_PROGRESS,
        )
        resp = self.client.get(reverse('index'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.context['completed_applications']), 4)
        self.assertEqual(resp.context['in_progress_count'], 1)

    def test_user_can_create_and_delete_new_application(self):
        self.client.login(username='client-1', password='password123')
        resp = self.client.post(reverse('application_create'), {
            'title': 'Новая кухня',
            'description': 'Светлая кухня',
            'category': self.cat.pk,
            'room_photo': create_test_image('kitchen.png'),
        })
        self.assertRedirects(resp, reverse('profile'))
        app = DesignApplication.objects.get(title='Новая кухня')
        self.assertEqual(app.status, DesignApplication.STATUS_NEW)

        del_resp = self.client.post(reverse('application_delete', args=[app.pk]))
        self.assertRedirects(del_resp, reverse('profile'))
        self.assertFalse(DesignApplication.objects.filter(pk=app.pk).exists())

    def test_user_cannot_delete_in_progress_application(self):
        app = DesignApplication.objects.create(
            user=self.user, title='В работе', description='Описание',
            category=self.cat, room_photo=create_test_image('p.png'),
            status=DesignApplication.STATUS_IN_PROGRESS,
            admin_comment='Работаем',
        )
        self.client.login(username='client-1', password='password123')
        resp = self.client.post(reverse('application_delete', args=[app.pk]))
        self.assertEqual(resp.status_code, 403)
        self.assertTrue(DesignApplication.objects.filter(pk=app.pk).exists())

    def test_admin_can_change_status_and_manage_categories(self):
        app = DesignApplication.objects.create(
            user=self.user, title='Гостиная', description='Описание',
            category=self.cat, room_photo=create_test_image('g.png'),
            status=DesignApplication.STATUS_NEW,
        )
        self.client.login(username='admin', password='adminpassword123')
        resp_fail = self.client.post(reverse('admin_change_status', args=[app.pk]), {
            'status': DesignApplication.STATUS_IN_PROGRESS,
            'admin_comment': '',
        })
        self.assertEqual(resp_fail.status_code, 200)

        resp_ok = self.client.post(reverse('admin_change_status', args=[app.pk]), {
            'status': DesignApplication.STATUS_IN_PROGRESS,
            'admin_comment': 'Взято в работу дизайнером',
        })
        self.assertRedirects(resp_ok, reverse('admin_dashboard'))
        app.refresh_from_db()
        self.assertEqual(app.status, DesignApplication.STATUS_IN_PROGRESS)

        self.client.post(reverse('admin_categories'), {'name': 'Эскиз'})
        new_cat = Category.objects.get(name='Эскиз')
        self.client.post(reverse('admin_category_delete', args=[new_cat.pk]))
        self.assertFalse(Category.objects.filter(name='Эскиз').exists())
