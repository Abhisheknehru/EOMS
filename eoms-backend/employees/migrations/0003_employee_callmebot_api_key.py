from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("employees", "0002_employee_team"),
    ]

    operations = [
        migrations.AddField(
            model_name="employee",
            name="callmebot_api_key",
            field=models.CharField(
                blank=True,
                default="",
                help_text="CallMeBot API key for WhatsApp notifications.",
                max_length=20,
            ),
        ),
    ]
