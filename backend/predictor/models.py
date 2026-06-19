from django.db import models

class PredictionHistory(models.Model):
    image = models.ImageField(upload_to="predictions/")  # saves image
    disease = models.CharField(max_length=50)
    confidence = models.FloatField()
    solution = models.TextField(blank=True, null=True)  # NEW: stores treatment solution
    important = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.disease} ({self.confidence:.2f})"
    
    class Meta:
        ordering = ['-created_at']  # Newest first by default