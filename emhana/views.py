from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
import json

from .models import Appointment, Patient, Doctor


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('emhana:dashboard')

        return render(request, 'login.html', {
            'form': form,
            'error': 'Неверный логин или пароль'
        })

    form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('emhana:login')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            return render(request, 'register.html', {
                'error': 'Пароли не совпадают'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {
                'error': 'Пользователь уже существует'
            })

        User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        return redirect('emhana:login')

    return render(request, 'register.html')


@login_required
def dashboard_view(request):

    # берем 30 дней (чтобы график не был пустым)
    start_date = timezone.now() - timedelta(days=30)

    # =========================
    # 1. ЛИНЕЙНЫЙ ГРАФИК
    # =========================
    appointments_by_day = (
        Appointment.objects
        .filter(date_time__gte=start_date)
        .annotate(day=TruncDate('date_time'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )

    dates = []
    counts = []

    for obj in appointments_by_day:
        if obj['day']:
            dates.append(obj['day'].strftime('%d.%m'))
        else:
            dates.append('—')
        counts.append(obj['count'])

    # защита от пустого графика
    if not dates:
        dates = ["Нет данных"]
        counts = [0]

    # =========================
    # 2. DOUGHNUT (СТАТУСЫ)
    # =========================
    status_map = {
        'pending': 'Ожидает',
        'completed': 'Завершен',
        'cancelled': 'Отменен'
    }

    status_data = (
        Appointment.objects
        .values('status')
        .annotate(count=Count('id'))
    )

    status_labels = []
    status_counts = []

    for obj in status_data:
        status_labels.append(status_map.get(obj['status'], obj['status']))
        status_counts.append(obj['count'])

    # защита от пустоты
    if not status_labels:
        status_labels = ["Нет данных"]
        status_counts = [1]

    # =========================
    # CONTEXT
    # =========================
    context = {
        'dates_json': json.dumps(dates),
        'counts_json': json.dumps(counts),

        'status_labels_json': json.dumps(status_labels),
        'status_counts_json': json.dumps(status_counts),

        'total_patients': Patient.objects.count(),
        'pending_appointments': Appointment.objects.filter(status='pending').count(),
    }

    return render(request, 'dashboard.html', context)


@login_required
def appointment_list_view(request):
    appointments = Appointment.objects.all().order_by('-date_time')

    status_filter = request.GET.get('status')
    doctor_filter = request.GET.get('doctor_id')

    if status_filter:
        appointments = appointments.filter(status=status_filter)

    if doctor_filter:
        appointments = appointments.filter(doctor_id=doctor_filter)

    doctors = Doctor.objects.all()

    return render(request, 'appointment_list.html', {
        'appointments': appointments,
        'doctors': doctors,
    })


from .forms import AppointmentForm


@login_required
def appointment_create_view(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('emhana:appointment_list')
        else:
            print(form.errors)

    else:
        form = AppointmentForm()

    return render(request, 'appointment_create.html', {
        'form': form
    })

from django.shortcuts import get_object_or_404


@login_required
def appointment_update_view(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)

        if form.is_valid():
            form.save()
            return redirect('emhana:appointment_list')
    else:
        form = AppointmentForm(instance=appointment)

    return render(request, 'appointment_create.html', {
        'form': form,
        'edit_mode': True
    })


@login_required
def appointment_delete_view(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    if request.method == 'POST':
        appointment.delete()
        return redirect('emhana:appointment_list')

    return render(request, 'appointment_delete.html', {
        'appointment': appointment
    })