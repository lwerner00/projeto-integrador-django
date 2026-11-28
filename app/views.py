from django.shortcuts import render


from .models import Cliente

def home(request):
    return render(request, 'index.html')