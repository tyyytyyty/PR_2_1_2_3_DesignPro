from io import BytesIO
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw
from design.models import CustomUser, Category, DesignApplication


def make_room_preview(filename, wall_color, accent_color):
    img = Image.new('RGB', (800, 500), color=wall_color)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 360, 800, 500], fill=(220, 210, 195))
    draw.rectangle([90, 70, 310, 250], fill=(235, 245, 255), outline=(255, 255, 255), width=8)
    draw.line([200, 70, 200, 250], fill=(255, 255, 255), width=6)
    draw.line([90, 160, 310, 160], fill=(255, 255, 255), width=6)
    draw.rectangle([470, 90, 690, 230], fill=accent_color, outline=(255, 255, 255), width=6)
    draw.rectangle([180, 290, 620, 390], fill=accent_color, outline=(50, 50, 50), width=3)
    draw.rectangle([160, 320, 200, 390], fill=(70, 70, 70))
    draw.rectangle([600, 320, 640, 390], fill=(70, 70, 70))
    buf = BytesIO()
    img.save(buf, format='PNG')
    return ContentFile(buf.getvalue(), name=filename)


class Command(BaseCommand):
    help = 'Наполняет базу данных Design.pro тестовыми данными'

    def handle(self, *args, **options):
        admin_user, created = CustomUser.objects.get_or_create(
            username='admin',
            defaults={
                'fio': 'Администратор Системы',
                'email': 'admin@designpro.local',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin12345')
            admin_user.save()

        client_user, created = CustomUser.objects.get_or_create(
            username='ivan',
            defaults={
                'fio': 'Иванов Иван Иванович',
                'email': 'ivan@designpro.local',
            }
        )
        if created:
            client_user.set_password('user12345')
            client_user.save()

        cat_3d, _ = Category.objects.get_or_create(name='3D-дизайн')
        cat_2d, _ = Category.objects.get_or_create(name='2D-дизайн')
        cat_sketch, _ = Category.objects.get_or_create(name='Эскиз')
        cat_replan, _ = Category.objects.get_or_create(name='Перепланировка')

        if DesignApplication.objects.count() == 0:
            demo_done = [
                ('Гостиная в стиле минимализм', 'Светлые тона, панорамные окна, натуральное дерево.', cat_3d, (186, 202, 214), (46, 82, 102)),
                ('Кухня-студия с островом', 'Функциональное зонирование кухни площадью 22 кв. м.', cat_replan, (194, 212, 198), (76, 114, 86)),
                ('Скандинавская спальня', 'Уютная спальня с натуральным текстилем и мягким светом.', cat_2d, (212, 198, 216), (112, 86, 120)),
                ('Кабинет в стиле лофт', 'Кирпичная стена, рабочее место у окна и стеллаж.', cat_sketch, (218, 200, 186), (138, 86, 58)),
            ]
            for i, (title, desc, cat, wall, accent) in enumerate(demo_done, start=1):
                DesignApplication.objects.create(
                    user=client_user,
                    title=title,
                    description=desc,
                    category=cat,
                    room_photo=make_room_preview(f'room_done_{i}.png', (165, 165, 165), (115, 115, 115)),
                    design_photo=make_room_preview(f'design_done_{i}.png', wall, accent),
                    status=DesignApplication.STATUS_DONE,
                    admin_comment='Проект сдан заказчику.',
                )

            DesignApplication.objects.create(
                user=client_user,
                title='Детская комната для школьника',
                description='Рабочая зона, кровать-чердак и места хранения.',
                category=cat_3d,
                room_photo=make_room_preview('room_progress_1.png', (180, 195, 210), (95, 120, 145)),
                status=DesignApplication.STATUS_IN_PROGRESS,
                admin_comment='Назначен дизайнер, готовим 3D-визуализацию.',
            )
            DesignApplication.objects.create(
                user=client_user,
                title='Прихожая в современном стиле',
                description='Встроенный шкаф-купе и мягкая подсветка.',
                category=cat_2d,
                room_photo=make_room_preview('room_new_1.png', (195, 190, 180), (125, 115, 100)),
                status=DesignApplication.STATUS_NEW,
            )

        self.stdout.write(self.style.SUCCESS(
            'База данных Design.pro заполнена. Аккаунты: admin/admin12345, ivan/user12345'
        ))
