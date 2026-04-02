from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('network', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='TeamMember',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=120)),
                ('role', models.CharField(max_length=120)),
                ('short_bio', models.TextField(blank=True)),
                ('email', models.EmailField(blank=True, max_length=254)),
                ('highlight', models.CharField(blank=True, help_text='Ex. modélisation, déploiement, analyse.', max_length=140)),
                ('display_order', models.PositiveIntegerField(default=0)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'verbose_name': 'Membre du groupe',
                'verbose_name_plural': 'Membres du groupe',
                'ordering': ['display_order', 'full_name'],
            },
        ),
    ]
