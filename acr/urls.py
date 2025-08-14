from django.urls import path
from . import views

urlpatterns = [
    path('token/', views.obtain_auth_token, name='api_token_auth'),
    path('snapshots/', views.snapshots_view, name='api_snapshots'),
]