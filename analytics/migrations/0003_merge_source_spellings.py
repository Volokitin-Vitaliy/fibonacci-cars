from django.db import migrations


def merge(apps, schema_editor):
    """Old rows: 'instagram', 'ig', 'tiktok'... become the same names new rows get."""
    from analytics.tracking import UTM_ALIASES
    PageView = apps.get_model('analytics', 'PageView')
    for alias, name in UTM_ALIASES.items():
        PageView.objects.filter(source__iexact=alias).exclude(source=name).update(source=name)


class Migration(migrations.Migration):
    dependencies = [('analytics', '0002_pageview_is_human')]
    operations = [migrations.RunPython(merge, migrations.RunPython.noop)]
