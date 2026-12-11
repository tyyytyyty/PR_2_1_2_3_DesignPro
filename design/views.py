from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponseForbidden

from .models import Category, DesignApplication
from .forms import (
    UserRegisterForm,
    UserLoginForm,
    DesignApplicationForm,
    ApplicationStatusForm,
    CategoryForm,
)


def index(request):
    completed_applications = (
        DesignApplication.objects.filter(status=DesignApplication.STATUS_DONE)
        .select_related('category', 'user')[:4]
    )
    in_progress_count = DesignApplication.objects.filter(
        status=DesignApplication.STATUS_IN_PROGRESS
    ).count()

    return render(request, 'design/index.html', {
        'completed_applications': completed_applications,
        'in_progress_count': in_progress_count,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация выполнена.')
            return redirect('profile')
    else:
        form = UserRegisterForm()

    return render(request, 'design/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'design/login.html'
    authentication_form = UserLoginForm
    redirect_authenticated_user = False


class CustomLogoutView(LogoutView):
    next_page = 'index'


@login_required
def profile_view(request):
    status_filter = request.GET.get('status', '')
    applications = DesignApplication.objects.filter(user=request.user).select_related('category')
    if status_filter in dict(DesignApplication.STATUS_CHOICES):
        applications = applications.filter(status=status_filter)

    return render(request, 'design/profile.html', {
        'applications': applications,
        'status_filter': status_filter,
        'status_choices': DesignApplication.STATUS_CHOICES,
    })


@login_required
def application_create(request):
    if request.method == 'POST':
        form = DesignApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            app.status = DesignApplication.STATUS_NEW
            app.save()
            messages.success(request, f'Заявка "{app.title}" создана.')
            return redirect('profile')
    else:
        form = DesignApplicationForm()

    return render(request, 'design/application_form.html', {'form': form})


@login_required
def application_delete(request, pk):
    app = get_object_or_404(DesignApplication, pk=pk, user=request.user)

    if not app.can_be_deleted_by_user():
        messages.error(request, 'Удалить можно только заявку со статусом "Новая".')
        return HttpResponseForbidden('Нельзя удалить заявку, которая уже принята в работу или выполнена.')

    if request.method == 'POST':
        title = app.title
        app.delete()
        messages.success(request, f'Заявка "{title}" удалена.')
        return redirect('profile')

    return render(request, 'design/application_confirm_delete.html', {'application': app})


@staff_member_required(login_url='login')
def admin_dashboard(request):
    status_filter = request.GET.get('status', '')
    applications = DesignApplication.objects.all().select_related('category', 'user')
    if status_filter in dict(DesignApplication.STATUS_CHOICES):
        applications = applications.filter(status=status_filter)

    return render(request, 'design/admin_dashboard.html', {
        'applications': applications,
        'status_filter': status_filter,
        'status_choices': DesignApplication.STATUS_CHOICES,
    })


@staff_member_required(login_url='login')
def admin_change_status(request, pk):
    app = get_object_or_404(DesignApplication, pk=pk)

    if app.status == DesignApplication.STATUS_DONE:
        messages.warning(request, 'Статус уже выполненной заявки изменить нельзя.')
        return redirect('admin_dashboard')

    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, request.FILES, instance=app)
        if form.is_valid():
            form.save()
            messages.success(request, f'Статус заявки "{app.title}" изменён на "{app.get_status_display()}".')
            return redirect('admin_dashboard')
    else:
        form = ApplicationStatusForm(instance=app)

    return render(request, 'design/admin_change_status.html', {
        'application': app,
        'form': form,
    })


@staff_member_required(login_url='login')
def admin_categories(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save()
            messages.success(request, f'Категория "{cat.name}" добавлена.')
            return redirect('admin_categories')
    else:
        form = CategoryForm()

    categories = Category.objects.all()
    return render(request, 'design/admin_categories.html', {
        'categories': categories,
        'form': form,
    })


@staff_member_required(login_url='login')
def admin_category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.success(request, f'Категория "{name}" удалена.')
        return redirect('admin_categories')

    return render(request, 'design/admin_category_confirm_delete.html', {'category': category})
