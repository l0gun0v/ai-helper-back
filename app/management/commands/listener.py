from django.core.management.base import BaseCommand
from listener.listener import run


class Command(BaseCommand):
    help = "Listener job (execute transactions with some conditions)"

    def handle(self, *args, **kwargs):
        run()
