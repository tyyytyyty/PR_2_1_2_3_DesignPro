from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('applications/create/', views.application_create, name='application_create'),
    path('applications/<int:pk>/delete/', views.application_delete, name='application_delete'),
    path('superadmin/', views.admin_dashboard, name='admin_dashboard'),
    path('superadmin/applications/<int:pk>/status/', views.admin_change_status, name='admin_change_status'),
    path('superadmin/categories/', views.admin_categories, name='admin_categories'),
    path('superadmin/categories/<int:pk>/delete/', views.admin_category_delete, name='admin_category_delete'),
]
