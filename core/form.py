from django import forms
from django.contrib.auth.models import User
from .models import Clientes

class ClienteRegistroForm(forms.ModelForm):
    class Meta:
        model = Clientes
        fields = [
            'dni_cliente',
            'nombre_local_cliente',
            'celular_cliente',
        ]

class UserRegistroForm(forms.ModelForm):
    # Agregamos widgets para los campos manuales
    email = forms.EmailField(
        required=True, 
        label="Correo Electrónico",
        widget=forms.EmailInput(attrs={'class': 'input-auth'})
    )
    first_name = forms.CharField(
        max_length=150, 
        label="Nombre",
        widget=forms.TextInput(attrs={'class': 'input-auth'})
    )
    last_name = forms.CharField(
        max_length=150,
        label="Apellido", 
        widget=forms.TextInput(attrs={'class': 'input-auth'})
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'input-auth'}), 
        label="Confirmar Contraseña"
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'input-auth'}),
            'password': forms.PasswordInput(attrs={'class': 'input-auth'})
        }

class ClienteRegistroForm(forms.ModelForm):
    class Meta:
        model = Clientes
        fields = ['dni_cliente', 'nombre_local_cliente', 'celular_cliente']
        widgets = {
            'dni_cliente': forms.NumberInput(attrs={'class': 'input-auth'}),
            'nombre_local_cliente': forms.TextInput(attrs={'class': 'input-auth'}),
            'celular_cliente': forms.TextInput(attrs={'class': 'input-auth'}),
        }