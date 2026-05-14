from django import forms
from .models import Appointment, Patient


class AppointmentForm(forms.ModelForm):
    iin = forms.CharField(max_length=12)
    full_name = forms.CharField(max_length=255)
    phone = forms.CharField(max_length=20)

    class Meta:
        model = Appointment
        fields = ['doctor', 'date_time', 'status', 'notes']

    def save(self, commit=True):
        appointment = super().save(commit=False)

        patient, created = Patient.objects.get_or_create(
            iin=self.cleaned_data['iin'],
            defaults={
                'full_name': self.cleaned_data['full_name'],
                'phone': self.cleaned_data['phone']
            }
        )

        appointment.patient = patient

        if commit:
            appointment.save()

        return appointment