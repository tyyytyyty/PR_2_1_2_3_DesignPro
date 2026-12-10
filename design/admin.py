from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Category, DesignApplication


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('fio', 'username', 'email', 'is_staff', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительные данные', {'fields': ('fio',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительные данные', {'fields': ('fio', 'email')}),
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(DesignApplication)
class DesignApplicationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'status', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'description', 'user__fio', 'user__username')
