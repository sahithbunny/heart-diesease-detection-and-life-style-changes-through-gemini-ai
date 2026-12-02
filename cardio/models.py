from django.db import models
from django.contrib.auth.models import User
class HealthReview(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name="health_reviews")
    created_at=models.DateTimeField(auto_now_add=True)
    age=models.PositiveSmallIntegerField(null=True,blank=True)
    sex=models.CharField(max_length=30,blank=True)
    height_cm=models.DecimalField(max_digits=5,decimal_places=1,null=True,blank=True)
    weight_kg=models.DecimalField(max_digits=5,decimal_places=1,null=True,blank=True)
    activity_level=models.CharField(max_length=40,blank=True)
    smoking=models.CharField(max_length=30,blank=True)
    known_conditions=models.TextField(blank=True)
    medications=models.TextField(blank=True)
    symptoms=models.TextField(blank=True)
    report_text=models.TextField(blank=True)
    uploaded_file=models.FileField(upload_to="health_uploads/%Y/%m/",blank=True,null=True)
    ai_output=models.JSONField(default=dict,blank=True)
    class Meta: ordering=["-created_at"]
