from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect

class Administrador:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin/'):
            user = request.user
            if not (user.is_authenticated and user.is_superuser):
                return redirect('Turismo')

        if request.path.startswith('/mis-reservas/'):
            user = request.user
            if not (user.is_authenticated):
                return redirect('Turismo')

        return self.get_response(request)