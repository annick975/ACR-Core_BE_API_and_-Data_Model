from rest_framework import serializers
from .models import Snapshot

class SnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Snapshot
        fields = ['id', 'agent_id', 'snapshot_data', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_snapshot_data(self, value):
        """
        Validate that snapshot_data contains expected structure
        """
        if not isinstance(value, dict):
            raise serializers.ValidationError("snapshot_data must be a JSON object")
        
        # Optional: Add specific validation for expected fields
        # expected_fields = ['installed_software', 'running_processes', 'services']
        # for field in expected_fields:
        #     if field not in value:
        #         raise serializers.ValidationError(f"Missing required field: {field}")
        
        return value
