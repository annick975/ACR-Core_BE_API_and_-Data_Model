from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Authentication endpoints
    path('auth/token/', views.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/legacy-token/', views.obtain_auth_token, name='api_token_auth'),  # Legacy endpoint
    
    # Core API endpoints
    path('snapshots/submit/', views.submit_snapshot, name='submit_snapshot'),
    path('snapshots/', views.list_snapshots, name='list_snapshots'),
    path('snapshots/<int:snapshot_id>/', views.snapshot_detail, name='snapshot_detail'),
    
    # Agent management endpoints
    path('agents/', views.list_agents, name='list_agents'),
    path('agents/<str:agent_id>/', views.agent_detail, name='agent_detail'),
    
    # Status endpoint
    path('status/', views.api_status, name='api_status'),
]