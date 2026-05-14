from django.core.management.base import BaseCommand
from faker import Faker
import random
from django.contrib.auth.models import User

from emhana.models import Patient, Doctor, Appointment
from django.utils import timezone
from datetime import timedelta

fake = Faker('ru_RU')


class Command(BaseCommand):
    help = "Generate fake data for load testing"

    def handle(self, *args, **kwargs):

        self.stdout.write("Deleting old data...")

        Appointment.objects.all().delete()
        Patient.objects.all().delete()
        Doctor.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()

        self.stdout.write("Creating doctors...")

        doctors = []
        for i in range(10):
            user = User.objects.create_user(
                username=fake.user_name() + str(i),
                password="123456"
            )

            doctor = Doctor.objects.create(
                user=user,
                specialty=random.choice([
                    "Терапевт",
                    "Хирург",
                    "Кардиолог",
                    "Педиатр",
                    "Невролог"
                ])
            )
            doctors.append(doctor)

        self.stdout.write("Creating patients...")

        patients = []
        for _ in range(500):
            patient = Patient.objects.create(
                iin=str(fake.random_number(digits=12, fix_len=True)),
                full_name=fake.name(),
                phone=fake.phone_number()
            )
            patients.append(patient)

        self.stdout.write("Creating appointments...")

        for _ in range(1500):  # нагрузка
            Appointment.objects.create(
                patient=random.choice(patients),
                doctor=random.choice(doctors),
                date_time=timezone.now() - timedelta(days=random.randint(0, 60)),
                status=random.choice(['pending', 'completed', 'cancelled']),
                notes=fake.text(max_nb_chars=50)
            )

        self.stdout.write(self.style.SUCCESS("DONE: 1500 appointments created"))