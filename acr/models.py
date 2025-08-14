from django.db import models
import json

class Snapshot(models.Model):
    agent_id = models.CharField(max_length=255)
    snapshot_data = models.JSONField()  # Stores the nested JSON data
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Snapshot {self.agent_id} - {self.created_at}"
