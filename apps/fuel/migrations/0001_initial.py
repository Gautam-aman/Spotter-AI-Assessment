from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='FuelStation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('opis_truckstop_id', models.CharField(blank=True, max_length=64)),
                ('name', models.CharField(max_length=255)),
                ('address', models.CharField(blank=True, max_length=255)),
                ('city', models.CharField(max_length=120)),
                ('state', models.CharField(max_length=10)),
                ('rack_id', models.CharField(blank=True, max_length=64)),
                ('fuel_price', models.DecimalField(decimal_places=3, max_digits=6)),
                ('latitude', models.FloatField(blank=True, null=True)),
                ('longitude', models.FloatField(blank=True, null=True)),
            ],
            options={'indexes': [models.Index(fields=['opis_truckstop_id'], name='apps_fuel_s_opis_tr_7f78bb_idx'), models.Index(fields=['state', 'city'], name='apps_fuel_s_state_8d6a02_idx'), models.Index(fields=['latitude', 'longitude'], name='apps_fuel_s_latitud_c7aa6f_idx'), models.Index(fields=['fuel_price'], name='apps_fuel_s_fuel_pr_462e5c_idx')]},
        ),
    ]
