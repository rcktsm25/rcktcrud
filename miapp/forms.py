from io import BytesIO
import warnings

from django import forms
from django.contrib.auth.models import User
from PIL import Image, ImageOps, UnidentifiedImageError

from .models import Dato


class DatoForm(forms.ModelForm):
    # Valido los datos antes de guardarlos y reutilizo el formulario al crear y editar.
    class Meta:
        model = Dato
        fields = ["nombre", "valor", "activo"]
        labels = {"nombre": "Nombre", "valor": "Valor", "activo": "Registro activo"}
        help_texts = {
            "nombre": "Hasta 100 caracteres.",
            "valor": "Ingresa un número entero.",
            "activo": "Desmarca esta opción si quieres dejarlo inactivo sin borrarlo.",
        }
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Ej. Cuadernos", "autofocus": True}),
            "valor": forms.NumberInput(attrs={"placeholder": "Ej. 24", "step": "1"}),
        }


class PerfilForm(forms.ModelForm):
    cargo = forms.CharField(label="Cargo o descripción", max_length=80, required=False)
    foto = forms.FileField(label="Foto de perfil", required=False,
                           help_text="JPG, PNG o WebP. Hasta 2 MB y 4096 × 4096 píxeles.",
                           widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}))
    quitar_foto = forms.BooleanField(label="Quitar mi foto actual", required=False)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"first_name": "Nombre", "last_name": "Apellido", "email": "Correo electrónico"}

    def clean_foto(self):
        archivo = self.cleaned_data.get("foto")
        if not archivo:
            return None
        if archivo.size > 2 * 1024 * 1024:
            raise forms.ValidationError("La foto no puede superar los 2 MB.")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(archivo) as imagen:
                    if imagen.format not in {"JPEG", "PNG", "WEBP"}:
                        raise forms.ValidationError("Elige una foto JPG, PNG o WebP.")
                    if max(imagen.size) > 4096:
                        raise forms.ValidationError("La imagen no puede superar los 4096 píxeles por lado.")
                    imagen.load()
                    miniatura = ImageOps.fit(ImageOps.exif_transpose(imagen).convert("RGB"), (256, 256))
                    salida = BytesIO()
                    # Vuelvo a codificar los píxeles para descartar metadatos y contenido añadido.
                    miniatura.save(salida, format="JPEG", quality=85)
                    return salida.getvalue()
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
            raise forms.ValidationError("No pude leer esa imagen. Prueba con otra foto válida.")

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("foto") and cleaned.get("quitar_foto"):
            self.add_error("foto", "Elige una foto nueva o marca quitar foto, no ambas opciones.")
        return cleaned
