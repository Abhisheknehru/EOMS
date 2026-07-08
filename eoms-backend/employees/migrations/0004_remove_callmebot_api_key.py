from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("employees", "0003_employee_callmebot_api_key"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="employee",
            name="callmebot_api_key",
        ),
    ]
