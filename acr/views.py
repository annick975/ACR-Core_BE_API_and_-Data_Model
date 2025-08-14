from django.shortcuts import render
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework import status
from .models import Snapshot
from .serializers import SnapshotSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def obtain_auth_token(request):
    """
    Custom token authentication view that accepts username and password
    and returns an authentication token.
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
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username
        })
    else:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )

@api_view(['POST', 'GET'])
@permission_classes([AllowAny])  # Change to [IsAuthenticated] if you want to require auth
def snapshots_view(request):
    """
    Handle snapshot data - POST to create, GET to list all snapshots
    """
    if request.method == 'POST':
        serializer = SnapshotSerializer(data=request.data)
        if serializer.is_valid():
            snapshot = serializer.save()
            return Response(
                {
                    'message': 'Snapshot created successfully',
                    'id': snapshot.id,
                    'agent_id': snapshot.agent_id,
                    'created_at': snapshot.created_at
                },
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    elif request.method == 'GET':
        snapshots = Snapshot.objects.all()
        serializer = SnapshotSerializer(snapshots, many=True)
        return Response(serializer.data)
