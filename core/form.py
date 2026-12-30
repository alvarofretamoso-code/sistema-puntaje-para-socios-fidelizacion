from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import Clientes


class UserRegistroForm(forms.ModelForm):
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

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', 'Las contraseñas no coinciden.')

        if password:
            try:
                validate_password(password, self.instance)
            except ValidationError as error:
                self.add_error('password', error)

        return cleaned_data


class ClienteRegistroForm(forms.ModelForm):
    email_cliente = forms.EmailField(
        label="Correo Electrónico",
        widget=forms.EmailInput(attrs={'class': 'input-auth'})
    )

    class Meta:
        model = Clientes
        fields = ['dni_cliente', 'nombre_local_cliente', 'email_cliente', 'celular_cliente']
        widgets = {
            'dni_cliente': forms.NumberInput(attrs={'class': 'input-auth'}),
            'nombre_local_cliente': forms.TextInput(attrs={'class': 'input-auth'}),
            'celular_cliente': forms.TextInput(attrs={'class': 'input-auth'}),
        }
