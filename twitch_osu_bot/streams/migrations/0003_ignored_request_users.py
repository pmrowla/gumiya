from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("streams", "0002_auto_20220428_1504"),
    ]

    operations = [
        migrations.AddField(
            model_name="botoptions",
            name="ignored_request_users",
            field=models.TextField(
                blank=True, default="", verbose_name="ignored request users"
            ),
        ),
    ]
