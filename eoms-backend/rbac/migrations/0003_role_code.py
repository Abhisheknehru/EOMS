from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("rbac", "0002_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="role",
            name="code",
            field=models.CharField(blank=True, db_index=True, max_length=20, null=True, unique=True),
        ),
    ]
