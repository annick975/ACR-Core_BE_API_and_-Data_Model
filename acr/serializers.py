from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Agent, SystemSnapshot


class AgentSerializer(serializers.ModelSerializer):
    """Serializer for Agent model"""
    snapshots_count = serializers.SerializerMethodField()
    last_snapshot = serializers.SerializerMethodField()
    
    class Meta:
        model = Agent
        fields = [
            'id', 'agent_id', 'hostname', 'ip_address', 'operating_system', 
            'os_version', 'last_seen', 'is_active', 'created_at', 'updated_at',
            'snapshots_count', 'last_snapshot'
        ]
        read_only_fields = ['id', 'last_seen', 'created_at', 'updated_at']
    
    def get_snapshots_count(self, obj):
        """Get total number of snapshots for this agent"""
        return obj.snapshots.count()
    
    def get_last_snapshot(self, obj):
        """Get timestamp of last snapshot"""
        last_snapshot = obj.snapshots.first()  # Already ordered by -timestamp
        return last_snapshot.timestamp if last_snapshot else None


class SystemSnapshotSerializer(serializers.ModelSerializer):
    """Serializer for SystemSnapshot model"""
    agent_info = serializers.SerializerMethodField(read_only=True)
    installed_software_count = serializers.ReadOnlyField()
    running_processes_count = serializers.ReadOnlyField()
    
    class Meta:
        model = SystemSnapshot
        fields = [
            'id', 'agent', 'timestamp', 'data', 'snapshot_type', 'data_size',
            'processing_status', 'agent_info', 'installed_software_count', 
            'running_processes_count'
        ]
        read_only_fields = ['id', 'timestamp', 'data_size', 'installed_software_count', 'running_processes_count']
    
    def get_agent_info(self, obj):
        """Get basic agent information"""
        return {
            'agent_id': obj.agent.agent_id,
            'hostname': obj.agent.hostname,
            'ip_address': obj.agent.ip_address
        }
    
    def validate_data(self, value):
        """
        Validate that data contains expected structure for system snapshots
        """
        if not isinstance(value, dict):
            raise serializers.ValidationError("data must be a JSON object")
        
        # Validate expected top-level fields
        expected_fields = ['installed_software', 'running_processes']
        missing_fields = []
        
        for field in expected_fields:
            if field not in value:
                missing_fields.append(field)
        
        if missing_fields:
            raise serializers.ValidationError(
                f"Missing required fields: {', '.join(missing_fields)}"
            )
        
        # Validate that required fields are lists
        for field in expected_fields:
            if not isinstance(value[field], list):
                raise serializers.ValidationError(
                    f"Field '{field}' must be a list"
                )
        
        # Optional: Validate services field if present
        if 'services' in value and not isinstance(value['services'], list):
            raise serializers.ValidationError("Field 'services' must be a list")
        
        return value


class SnapshotSubmissionSerializer(serializers.Serializer):
    """
    Serializer for the API endpoint that accepts snapshot submissions.
    This matches the expected format: {"agent_id": "hostname-123", "snapshot_data": {...}}
    """
    agent_id = serializers.CharField(max_length=255, help_text="Unique identifier for the agent")
    snapshot_data = serializers.JSONField(help_text="System data including installed_software, running_processes, etc.")
    snapshot_type = serializers.ChoiceField(
        choices=['full', 'incremental', 'security'], 
        default='full', 
        required=False
    )
    
    def validate_agent_id(self, value):
        """Validate agent_id format"""
        if not value or len(value.strip()) == 0:
            raise serializers.ValidationError("agent_id cannot be empty")
        return value.strip()
    
    def validate_snapshot_data(self, value):
        """
        Validate snapshot_data structure
        """
        if not isinstance(value, dict):
            raise serializers.ValidationError("snapshot_data must be a JSON object")
        
        # Check for required fields
        required_fields = ['installed_software', 'running_processes']
        missing_fields = []
        
        for field in required_fields:
            if field not in value:
                missing_fields.append(field)
        
        if missing_fields:
            raise serializers.ValidationError(
                f"snapshot_data missing required fields: {', '.join(missing_fields)}"
            )
        
        # Validate field types
        for field in required_fields:
            if not isinstance(value[field], list):
                raise serializers.ValidationError(
                    f"snapshot_data['{field}'] must be a list"
                )
        
        return value
    
    def create(self, validated_data):
        """
        Create or update agent and create new system snapshot
        """
        agent_id = validated_data['agent_id']
        snapshot_data = validated_data['snapshot_data']
        snapshot_type = validated_data.get('snapshot_type', 'full')
        
        # Get or create agent
        agent, created = Agent.objects.get_or_create(
            agent_id=agent_id,
            defaults={
                'hostname': agent_id.split('-')[0] if '-' in agent_id else agent_id,
                'is_active': True
            }
        )
        
        # Create system snapshot
        snapshot = SystemSnapshot.objects.create(
            agent=agent,
            data=snapshot_data,
            snapshot_type=snapshot_type,
            processing_status='pending'
        )
        
        return {
            'snapshot_id': snapshot.id,
            'agent_id': agent.agent_id,
            'timestamp': snapshot.timestamp,
            'message': 'Snapshot created successfully'
        }
