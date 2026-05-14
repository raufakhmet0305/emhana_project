from django.urls import path
from . import views

app_name = 'emhana'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('register/', views.register_view, name='register'),

    path('', views.dashboard_view, name='dashboard'),

    path('appointments/', views.appointment_list_view, name='appointment_list'),
    path('appointments/add/', views.appointment_create_view, name='appointment_create'),

    # ✔ NEW
    path('appointments/<int:pk>/edit/', views.appointment_update_view, name='appointment_update'),
    path('appointments/<int:pk>/delete/', views.appointment_delete_view, name='appointment_delete'),
]