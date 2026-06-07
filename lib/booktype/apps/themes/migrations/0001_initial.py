# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    dependencies = [
        ('editor', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='UserTheme',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('custom', models.TextField(default='{}', verbose_name='custom')),
                ('active', models.CharField(default='custom', max_length=32, verbose_name='active')),
                ('book', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, verbose_name='book', to='editor.Book')),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, default=None, verbose_name='owner', to=settings.AUTH_USER_MODEL, null=True)),
            ],
            options={
            },
            bases=(models.Model,),
        ),
    ]
