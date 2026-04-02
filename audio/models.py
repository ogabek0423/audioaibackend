from django.db import models

class AudioFile(models.Model):
    original_file = models.FileField(upload_to='uploads/')
    cleaned_file = models.FileField(upload_to='cleaned/', null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='pending')  # pending, processing, done

    def __str__(self):
        return self.original_file.name