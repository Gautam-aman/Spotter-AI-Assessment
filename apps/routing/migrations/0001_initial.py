from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='RouteCache',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start', models.CharField(max_length=255)),
                ('destination', models.CharField(max_length=255)),
                ('distance_miles', models.FloatField()),
                ('duration_hours', models.FloatField()),
                ('polyline', models.TextField()),
                ('geometry', models.JSONField(default=list)),
                ('cached_at', models.DateTimeField(auto_now=True)),
            ],
            options={'indexes': [models.Index(fields=['start', 'destination'], name='apps_routin_start_69f748_idx')], 'unique_together': {('start', 'destination')}},
        ),
    ]
