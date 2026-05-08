from django.db import models

# Create your models here.

class StripeEvent(models.Model):
    stripe_event_id = models.CharField(max_length= 120, unique=True)
    event_type = models.CharField(max_length=100, db_index=True)
    payload = models.JSONField()
    process_at = models.DateField(auto_now_add=True)
    error = models.TextField(blank=True)
    
    class Meta:
        app_label = 'billing'
        
    def __str__(self):
        return f'{self.event_type} ({self.stripe_event_id})'    
    
    