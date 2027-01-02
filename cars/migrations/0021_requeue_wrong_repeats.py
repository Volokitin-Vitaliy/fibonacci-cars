from django.db import migrations


def requeue(apps, schema_editor):
    """Posts skipped as "repeat" by the old, too broad check go back to the queue. The channel
    checks each again with the new rule, and drops the ones that waited too long."""
    ChannelPost = apps.get_model('cars', 'ChannelPost')
    ChannelPost.objects.filter(status='skipped', error__startswith='repeat').update(status='queued', error='')


class Migration(migrations.Migration):
    dependencies = [('cars', '0020_listing_packages')]
    operations = [migrations.RunPython(requeue, migrations.RunPython.noop)]
