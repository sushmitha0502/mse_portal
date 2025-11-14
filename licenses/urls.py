from django.urls import path
from . import views

app_name = 'licenses'

urlpatterns = [
    path('', views.list_applications, name='list'),
    path('apply/', views.apply_license, name='apply'),
    path('renew/', views.renew_license_lookup, name='renew_lookup'),
    path('renew/<str:license_number>/', views.renew_license, name='renew'),
    path('<int:pk>/', views.application_detail, name='detail'),
]


