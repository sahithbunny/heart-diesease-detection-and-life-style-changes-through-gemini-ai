from django import forms
from .models import HealthReview
import os
class HealthReviewForm(forms.ModelForm):
    consent=forms.BooleanField(required=True,label="I understand this is educational information, not a diagnosis or medical advice.")
    class Meta:
        model=HealthReview
        fields=["age","sex","height_cm","weight_kg","activity_level","smoking","known_conditions","medications","symptoms","report_text","uploaded_file"]
        widgets={"known_conditions":forms.Textarea(attrs={"rows":3}),"medications":forms.Textarea(attrs={"rows":2}),"symptoms":forms.Textarea(attrs={"rows":3}),"report_text":forms.Textarea(attrs={"rows":4})}
    def clean_uploaded_file(self):
        f=self.cleaned_data.get("uploaded_file")
        if f:
            if os.path.splitext(f.name)[1].lower() not in {".jpg",".jpeg",".png",".webp",".pdf",".docx",".txt"}:
                raise forms.ValidationError("Use JPG, PNG, WEBP, PDF, DOCX or TXT.")
            if f.size>10*1024*1024: raise forms.ValidationError("Maximum file size is 10 MB.")
        return f
