
from functools import wraps
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.conf import settings
from django.utils import timezone

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Destino, SesionUsuario
from .forms import DestinoForm
from .serializers import DestinoSerializer


# Decorador personalizado para verificar sesiones
def sesion_valida(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('login')

        session_key = request.session.session_key

        sesion = SesionUsuario.objects.filter(
            usuario=request.user,
            token_id=session_key,
            revocada=False,
            fecha_expiracion__gt=timezone.now()
        ).exists()

        if not sesion:
            logout(request)
            return redirect('login')

        return view_func(request, *args, **kwargs)

    return wrapper


# Vistas protegidas
@sesion_valida
def inicio(request):
    return render(request, 'destinos/inicio.html')


@sesion_valida
def lista_destinos(request):
    destinos = Destino.objects.all()
    return render(request, 'destinos/destinos.html', {
        'destinos': destinos
    })


@sesion_valida
def crear_destino(request):
    if request.method == 'POST':
        form = DestinoForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('lista_destinos')
    else:
        form = DestinoForm()

    return render(request, 'destinos/crear_destino.html', {
        'form': form
    })


@sesion_valida
def editar_destino(request, id):
    destino = get_object_or_404(Destino, id=id)

    if request.method == 'POST':
        form = DestinoForm(request.POST, instance=destino)

        if form.is_valid():
            form.save()
            return redirect('lista_destinos')
    else:
        form = DestinoForm(instance=destino)

    return render(request, 'destinos/editar_destino.html', {
        'form': form,
        'destino': destino
    })


@sesion_valida
def eliminar_destino(request, id):
    destino = get_object_or_404(Destino, id=id)

    if request.method == 'POST':
        destino.delete()
        return redirect('lista_destinos')

    return render(request, 'destinos/confirmar_eliminar.html', {
        'destino': destino
    })


# Inicio de sesión
def iniciar_sesion(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:
            login(request, usuario)

            request.session.set_expiry(settings.SESSION_COOKIE_AGE)
            request.session.save()

            SesionUsuario.objects.create(
                usuario=usuario,
                token_id=request.session.session_key,
                fecha_expiracion=timezone.now() + timedelta(
                    seconds=settings.SESSION_COOKIE_AGE
                )
            )

            return redirect('inicio')

        return render(request, 'destinos/login.html', {
            'error': 'Usuario o contraseña incorrectos.'
        })

    return render(request, 'destinos/login.html')


# Cierre de sesión y revocación
def cerrar_sesion(request):
    session_key = request.session.session_key

    if session_key:
        SesionUsuario.objects.filter(
            token_id=session_key,
            revocada=False
        ).update(revocada=True)

    logout(request)
    return redirect('login')


# API REST
class DestinoListCreateAPIView(generics.ListCreateAPIView):
    queryset = Destino.objects.all()
    serializer_class = DestinoSerializer
    permission_classes = [IsAuthenticated]


class DestinoDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Destino.objects.all()
    serializer_class = DestinoSerializer
    permission_classes = [IsAuthenticated]
