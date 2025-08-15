from django.shortcuts import render
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Agent, SystemSnapshot
from .serializers import (
    AgentSerializer, 
    SystemSnapshotSerializer, 
    SnapshotSubmissionSerializer
)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer with additional user info"""
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['username'] = user.username
        token['user_id'] = user.id
        token['is_staff'] = user.is_staff
        
        return token


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT token view"""
    serializer_class = CustomTokenObtainPairSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def obtain_auth_token(request):
    """
    Legacy token authentication view - kept for backward compatibility
    Returns both JWT and DRF Token for flexibility
    """
    username = request.data.get('username')
    password = request.data.get('password')
    
    if username is None or password is None:
        return Response(
            {'error': 'Please provide both username and password'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = authenticate(username=username, password=password)
    
    if user:
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        
        # Also generate DRF token for backward compatibility
        drf_token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'access_token': str(access_token),
            'refresh_token': str(refresh),
            'token': drf_token.key,  # Legacy DRF token
            'user_id': user.id,
            'username': user.username,
            'token_type': 'Bearer'
        })
    else:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_snapshot(request):
    """
    Secure endpoint for authenticated agents to submit system snapshots.
    Expected format: {"agent_id": "hostname-123", "snapshot_data": {...}}
    """
    serializer = SnapshotSubmissionSerializer(data=request.data)
    
    if serializer.is_valid():
        result = serializer.save()
        return Response(result, status=status.HTTP_201_CREATED)
    else:
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_agents(request):
    """
    List all registered agents with their basic information
    """
    agents = Agent.objects.all()
    serializer = AgentSerializer(agents, many=True)
    return Response({
        'count': agents.count(),
        'agents': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def agent_detail(request, agent_id):
    """
    Get detailed information about a specific agent
    """
    try:
        agent = Agent.objects.get(agent_id=agent_id)
        serializer = AgentSerializer(agent)
        
        # Get recent snapshots for this agent
        recent_snapshots = agent.snapshots.all()[:5]
        snapshot_serializer = SystemSnapshotSerializer(recent_snapshots, many=True)
        
        return Response({
            'agent': serializer.data,
            'recent_snapshots': snapshot_serializer.data
        })
    except Agent.DoesNotExist:
        return Response(
            {'error': f'Agent with id {agent_id} not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_snapshots(request):
    """
    List all system snapshots with filtering options
    """
    snapshots = SystemSnapshot.objects.all()
    
    # Optional filtering
    agent_id = request.query_params.get('agent_id')
    if agent_id:
        snapshots = snapshots.filter(agent__agent_id=agent_id)
    
    status_filter = request.query_params.get('status')
    if status_filter:
        snapshots = snapshots.filter(processing_status=status_filter)
    
    # Pagination
    limit = int(request.query_params.get('limit', 50))
    offset = int(request.query_params.get('offset', 0))
    
    total_count = snapshots.count()
    snapshots = snapshots[offset:offset + limit]
    
    serializer = SystemSnapshotSerializer(snapshots, many=True)
    
    return Response({
        'count': total_count,
        'limit': limit,
        'offset': offset,
        'snapshots': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def snapshot_detail(request, snapshot_id):
    """
    Get detailed information about a specific snapshot
    """
    try:
        snapshot = SystemSnapshot.objects.get(id=snapshot_id)
        serializer = SystemSnapshotSerializer(snapshot)
        return Response(serializer.data)
    except SystemSnapshot.DoesNotExist:
        return Response(
            {'error': f'Snapshot with id {snapshot_id} not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def api_status(request):
    """
    API health check and status endpoint
    """
    return Response({
        'status': 'active',
        'message': 'ACR Core Backend API is running',
        'version': '1.0.0',
        'authentication': 'JWT',
        'database': 'PostgreSQL',
        'endpoints': {
            'auth': '/api/auth/',
            'submit_snapshot': '/api/snapshots/submit/',
            'list_agents': '/api/agents/',
            'list_snapshots': '/api/snapshots/',
        }
    })
