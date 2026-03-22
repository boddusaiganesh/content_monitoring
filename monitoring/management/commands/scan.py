from django.core.management.base import BaseCommand
from monitoring.services.scanner import run_scan


class Command(BaseCommand):
    help = 'Run a content scan against the chosen source'

    def add_arguments(self, parser):
        parser.add_argument('--source', type=str, default='mock')

    def handle(self, *args, **options):
        source = options['source']
        self.stdout.write(f'Running scan with source: {source}')
        result = run_scan(source=source)
        for key, value in result.items():
            self.stdout.write(f'  {key}: {value}')
        self.stdout.write(self.style.SUCCESS('Scan complete.'))