from django.shortcuts import render

# Create your views here.

def Turismo(request):
    return render(request, 'core/agencia.html')