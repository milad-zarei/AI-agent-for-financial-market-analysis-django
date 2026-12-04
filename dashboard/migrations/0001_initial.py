from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Bulletin",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("post_id", models.CharField(blank=True, max_length=100, null=True, unique=True)),
                ("published_at", models.DateTimeField(blank=True, null=True)),
                ("source_text", models.TextField()),
                ("prices", models.JSONField(default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["published_at", "created_at"]},
        ),
    ]
