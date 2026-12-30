from django.db import migrations

PATTERN = r'(^|\.)baidu\.com$'


def mark_bots(apps, schema_editor):
    """Visitors who came with a forged Baidu referrer were counted as people: they are bots."""
    PageView = apps.get_model('analytics', 'PageView')
    visitors = PageView.objects.filter(referrer__iregex=PATTERN).values('visitor')
    PageView.objects.filter(visitor__in=visitors).update(is_human=False)


class Migration(migrations.Migration):
    dependencies = [('analytics', '0003_merge_source_spellings')]
    operations = [migrations.RunPython(mark_bots, migrations.RunPython.noop)]
