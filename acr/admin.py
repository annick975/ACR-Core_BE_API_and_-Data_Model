from django.contrib import admin
from .models import Agent, SystemSnapshot


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['agent_id', 'hostname', 'ip_address', 'operating_system', 'last_seen', 'is_active']
    list_filter = ['is_active', 'operating_system', 'created_at']
    search_fields = ['agent_id', 'hostname', 'ip_address']
    readonly_fields = ['created_at', 'updated_at', 'last_seen']
    ordering = ['-last_seen']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('agent_id', 'hostname', 'ip_address')
        }),
        ('System Details', {
            'fields': ('operating_system', 'os_version', 'is_active')
        }),
        ('Authentication', {
            'fields': ('user',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_seen'),
            'classes': ('collapse',)
        })
    )


@admin.register(SystemSnapshot)
class SystemSnapshotAdmin(admin.ModelAdmin):
    list_display = ['agent', 'timestamp', 'snapshot_type', 'processing_status', 'data_size', 'installed_software_count', 'running_processes_count']
    list_filter = ['snapshot_type', 'processing_status', 'timestamp', 'agent__operating_system']
    search_fields = ['agent__agent_id', 'agent__hostname']
    readonly_fields = ['timestamp', 'data_size', 'installed_software_count', 'running_processes_count']
    ordering = ['-timestamp']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('agent', 'snapshot_type', 'processing_status')
        }),
        ('Data', {
            'fields': ('data', 'data_size'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('timestamp', 'installed_software_count', 'running_processes_count'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('agent')
