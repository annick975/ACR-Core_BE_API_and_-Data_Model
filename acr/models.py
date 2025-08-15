from django.db import models
from django.contrib.auth.models import User
import json


class Agent(models.Model):
    """
    Represents a Windows system/endpoint that will send system data.
    Each agent corresponds to a unique Windows machine.
    """
    agent_id = models.CharField(max_length=255, unique=True, help_text="Unique identifier for the agent (e.g., hostname-123)")
    hostname = models.CharField(max_length=255, help_text="System hostname")
    ip_address = models.GenericIPAddressField(null=True, blank=True, help_text="Agent's IP address")
    operating_system = models.CharField(max_length=100, default="Windows", help_text="Operating system type")
    os_version = models.CharField(max_length=100, blank=True, help_text="OS version details")
    last_seen = models.DateTimeField(auto_now=True, help_text="Last time agent sent data")
    is_active = models.BooleanField(default=True, help_text="Whether agent is currently active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Optional: Link to Django User for authentication
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, 
                               help_text="Associated user account for authentication")
    
    class Meta:
        ordering = ['-last_seen']
        verbose_name = "Agent"
        verbose_name_plural = "Agents"
    
    def __str__(self):
        return f"Agent {self.agent_id} ({self.hostname})"


class SystemSnapshot(models.Model):
    """
    Stores system data snapshots from agents.
    Each snapshot contains installed software, running processes, and services data.
    """
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='snapshots',
                             help_text="The agent that submitted this snapshot")
    timestamp = models.DateTimeField(auto_now_add=True, help_text="When the snapshot was created")
    data = models.JSONField(help_text="JSON data containing system information")
    
    # Additional metadata
    snapshot_type = models.CharField(max_length=50, default="full", 
                                   choices=[
                                       ('full', 'Full System Snapshot'),
                                       ('incremental', 'Incremental Update'),
                                       ('security', 'Security Focused'),
                                   ])
    data_size = models.PositiveIntegerField(null=True, blank=True, help_text="Size of JSON data in bytes")
    processing_status = models.CharField(max_length=20, default="pending",
                                       choices=[
                                           ('pending', 'Pending Processing'),
                                           ('processed', 'Successfully Processed'),
                                           ('failed', 'Processing Failed'),
                                       ])
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "System Snapshot"
        verbose_name_plural = "System Snapshots"
        indexes = [
            models.Index(fields=['agent', '-timestamp']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['processing_status']),
        ]
    
    def __str__(self):
        return f"Snapshot from {self.agent.agent_id} at {self.timestamp}"
    
    def save(self, *args, **kwargs):
        # Calculate data size when saving
        if self.data:
            self.data_size = len(str(self.data).encode('utf-8'))
        super().save(*args, **kwargs)
    
    @property
    def installed_software_count(self):
        """Return count of installed software if available"""
        if self.data and 'installed_software' in self.data:
            return len(self.data['installed_software'])
        return 0
    
    @property
    def running_processes_count(self):
        """Return count of running processes if available"""
        if self.data and 'running_processes' in self.data:
            return len(self.data['running_processes'])
        return 0
