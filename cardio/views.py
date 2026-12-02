from pathlib import Path
from django.contrib import messages
from django.contrib.auth import login,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from django.shortcuts import render,redirect,get_object_or_404
from django.views.decorators.http import require_POST
from .forms import HealthReviewForm
from .models import HealthReview
from .ai import analyze_health_review,GeminiAnalysisError

def home(request): return render(request,"home.html")
def register_view(request):
    form=UserCreationForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        user=form.save(); login(request,user); return redirect("dashboard")
    return render(request,"auth.html",{"form":form,"heading":"Create your account","mode":"register"})
def login_view(request):
    form=AuthenticationForm(request,data=request.POST or None)
    if request.method=="POST" and form.is_valid():
        login(request,form.get_user()); return redirect(request.GET.get("next") or "dashboard")
    return render(request,"auth.html",{"form":form,"heading":"Welcome back","mode":"login"})
@require_POST
def logout_view(request): logout(request); return redirect("home")
@login_required
def dashboard(request):
    return render(request,"dashboard.html",{"form":HealthReviewForm(),"reviews":HealthReview.objects.filter(user=request.user)[:10]})
@login_required
@require_POST
def analyze(request):
    form=HealthReviewForm(request.POST,request.FILES)
    if not form.is_valid():
        return render(request,"dashboard.html",{"form":form,"reviews":HealthReview.objects.filter(user=request.user)[:10]})
    review=form.save(commit=False); review.user=request.user; review.save()
    try:
        review.ai_output=analyze_health_review(review); review.save(update_fields=["ai_output"])
        return redirect("report_detail",pk=review.pk)
    except GeminiAnalysisError as exc:
        print(f"HEALTH REVIEW ERROR: {exc}",flush=True)
        review.delete(); messages.error(request,str(exc)); return redirect("dashboard")
@login_required
def report_detail(request,pk):
    review=get_object_or_404(HealthReview,pk=pk,user=request.user)
    return render(request,"report.html",{"review":review,"result":review.ai_output})
