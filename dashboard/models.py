from django.db import models
class Bulletin(models.Model):
    post_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    source_text = models.TextField()
    prices = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["published_at", "created_at"]
    def __str__(self):
        return f"Bulletin {self.post_id or self.pk}"
