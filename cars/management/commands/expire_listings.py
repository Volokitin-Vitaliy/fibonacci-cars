from django.core.management.base import BaseCommand

from cars.selling import delete_old_drafts
from cars.services import expire_listings


class Command(BaseCommand):
    help = 'Deactivate user listings whose month is over; delete unpaid drafts older than a month.'

    def handle(self, *args, **options):
        self.stdout.write(f'Expired listings: {expire_listings()}; old unpaid drafts deleted: {delete_old_drafts()}')
