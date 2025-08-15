import json
import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from acr.models import Agent, SystemSnapshot


class Command(BaseCommand):
    help = 'Create sample test data for ACR system development and demonstration'

    def add_arguments(self, parser):
        parser.add_argument(
            '--agents',
            type=int,
            default=5,
            help='Number of sample agents to create (default: 5)'
        )
        parser.add_argument(
            '--snapshots-per-agent',
            type=int,
            default=3,
            help='Number of snapshots per agent (default: 3)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before creating new sample data'
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            SystemSnapshot.objects.all().delete()
            Agent.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared.'))

        num_agents = options['agents']
        snapshots_per_agent = options['snapshots_per_agent']

        self.stdout.write(f'Creating {num_agents} sample agents...')
        
        # Sample data templates
        sample_hostnames = ['WIN-SERVER-01', 'DESKTOP-ABC123', 'LAPTOP-XYZ789', 'WORKSTATION-DEF456', 'SERVER-GHI789']
        sample_os_versions = ['Windows 10 Pro', 'Windows 11 Enterprise', 'Windows Server 2019', 'Windows Server 2022']
        
        sample_software = [
            {'name': 'Microsoft Office 365', 'version': '16.0.14326.20404', 'publisher': 'Microsoft Corporation'},
            {'name': 'Google Chrome', 'version': '108.0.5359.125', 'publisher': 'Google LLC'},
            {'name': 'Adobe Acrobat Reader DC', 'version': '22.003.20282', 'publisher': 'Adobe Inc.'},
            {'name': 'VLC Media Player', 'version': '3.0.18', 'publisher': 'VideoLAN'},
            {'name': 'Python 3.11', 'version': '3.11.1', 'publisher': 'Python Software Foundation'},
            {'name': 'Visual Studio Code', 'version': '1.74.2', 'publisher': 'Microsoft Corporation'},
            {'name': 'Windows Defender', 'version': '4.18.2211.5', 'publisher': 'Microsoft Corporation'},
            {'name': 'Notepad++', 'version': '8.4.8', 'publisher': 'Notepad++ Team'},
        ]
        
        sample_processes = [
            {'name': 'explorer.exe', 'pid': 1234, 'memory_usage': '45.2 MB', 'cpu_usage': '2.1%'},
            {'name': 'chrome.exe', 'pid': 5678, 'memory_usage': '234.8 MB', 'cpu_usage': '15.3%'},
            {'name': 'python.exe', 'pid': 9012, 'memory_usage': '67.4 MB', 'cpu_usage': '8.7%'},
            {'name': 'svchost.exe', 'pid': 3456, 'memory_usage': '23.1 MB', 'cpu_usage': '1.2%'},
            {'name': 'winlogon.exe', 'pid': 7890, 'memory_usage': '12.5 MB', 'cpu_usage': '0.5%'},
            {'name': 'dwm.exe', 'pid': 2345, 'memory_usage': '89.3 MB', 'cpu_usage': '3.8%'},
        ]
        
        sample_services = [
            {'name': 'Windows Update', 'status': 'Running', 'startup_type': 'Automatic'},
            {'name': 'Windows Defender Antivirus Service', 'status': 'Running', 'startup_type': 'Automatic'},
            {'name': 'DHCP Client', 'status': 'Running', 'startup_type': 'Automatic'},
            {'name': 'DNS Client', 'status': 'Running', 'startup_type': 'Automatic'},
            {'name': 'Windows Event Log', 'status': 'Running', 'startup_type': 'Automatic'},
            {'name': 'Task Scheduler', 'status': 'Running', 'startup_type': 'Automatic'},
        ]

        agents_created = 0
        snapshots_created = 0

        for i in range(num_agents):
            # Create agent
            hostname = sample_hostnames[i % len(sample_hostnames)]
            agent_id = f"{hostname.lower()}-{random.randint(100, 999)}"
            
            agent = Agent.objects.create(
                agent_id=agent_id,
                hostname=hostname,
                ip_address=f"192.168.1.{random.randint(10, 250)}",
                operating_system="Windows",
                os_version=random.choice(sample_os_versions),
                is_active=True
            )
            agents_created += 1
            
            self.stdout.write(f'Created agent: {agent.agent_id}')
            
            # Create snapshots for this agent
            for j in range(snapshots_per_agent):
                # Generate random snapshot data
                num_software = random.randint(4, len(sample_software))
                num_processes = random.randint(3, len(sample_processes))
                num_services = random.randint(3, len(sample_services))
                
                snapshot_data = {
                    'installed_software': random.sample(sample_software, num_software),
                    'running_processes': random.sample(sample_processes, num_processes),
                    'services': random.sample(sample_services, num_services),
                    'system_info': {
                        'total_memory': f"{random.randint(8, 32)} GB",
                        'available_memory': f"{random.randint(2, 16)} GB",
                        'cpu_usage': f"{random.randint(5, 85)}%",
                        'disk_usage': f"{random.randint(30, 90)}%",
                        'uptime': f"{random.randint(1, 30)} days"
                    },
                    'network_info': {
                        'active_connections': random.randint(10, 50),
                        'network_adapters': ['Ethernet', 'Wi-Fi'],
                        'firewall_status': 'Enabled'
                    }
                }
                
                # Create snapshot with timestamp spread over last 7 days
                timestamp_offset = timedelta(days=random.randint(0, 7), 
                                           hours=random.randint(0, 23),
                                           minutes=random.randint(0, 59))
                
                snapshot = SystemSnapshot.objects.create(
                    agent=agent,
                    data=snapshot_data,
                    snapshot_type=random.choice(['full', 'incremental', 'security']),
                    processing_status=random.choice(['pending', 'processed', 'processed', 'processed'])  # Bias toward processed
                )
                
                # Manually set timestamp to simulate historical data
                snapshot.timestamp = datetime.now() - timestamp_offset
                snapshot.save()
                
                snapshots_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {agents_created} agents and {snapshots_created} snapshots'
            )
        )
        
        # Create a sample user for authentication testing
        if not User.objects.filter(username='acr_admin').exists():
            user = User.objects.create_user(
                username='acr_admin',
                email='admin@acr-system.com',
                password='acr_password_123',
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(
                self.style.SUCCESS(
                    'Created admin user: acr_admin / acr_password_123'
                )
            )
        
        if not User.objects.filter(username='acr_agent').exists():
            user = User.objects.create_user(
                username='acr_agent',
                email='agent@acr-system.com',
                password='agent_password_123'
            )
            self.stdout.write(
                self.style.SUCCESS(
                    'Created agent user: acr_agent / agent_password_123'
                )
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                '\n=== Sample Data Creation Complete ===\n'
                'You can now:\n'
                '1. Test JWT authentication with the created users\n'
                '2. View agents and snapshots in Django admin\n'
                '3. Use the API endpoints to interact with the data\n'
                '4. Submit new snapshots using the /api/snapshots/submit/ endpoint'
            )
        )
