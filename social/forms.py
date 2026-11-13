from io import BytesIO

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.validators import URLValidator
from PIL import Image, ImageOps

from .models import Comment, DirectMessage, Member, Post, Report


class SignInForm(AuthenticationForm):
    def clean(self):
        username = self.cleaned_data.get("username", "")
        if "@" in username:
            member = Member.objects.filter(email__iexact=username).first()
            if member:
                self.cleaned_data["username"] = member.get_username()
        return super().clean()


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Member
        fields = ["username", "first_name", "email"]
        labels = {"first_name": "Nome"}

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if Member.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Este e-mail já está em uso.")
        return email


def clean_photo(upload, size):
    if not upload or not hasattr(upload, "image"):
        return upload
    if upload.size > 5 * 1024 * 1024:
        raise ValidationError("Envie uma imagem de até 5 MB.")
    if upload.image.format not in {"JPEG", "PNG", "WEBP", "GIF"}:
        raise ValidationError("Use JPG, PNG, WebP ou GIF.")
    if upload.image.width * upload.image.height > 20_000_000:
        raise ValidationError("A imagem pode ter até 20 megapixels.")
    upload.seek(0)
    with Image.open(upload) as source:
        photo = ImageOps.exif_transpose(source).convert("RGB")
        photo.thumbnail((size, size))
        output = BytesIO()
        photo.save(output, format="JPEG", quality=88, optimize=True)
    return SimpleUploadedFile("imagem.jpg", output.getvalue(), content_type="image/jpeg")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ["first_name", "last_name", "course", "bio", "avatar"]
        labels = {"first_name": "Nome", "last_name": "Sobrenome"}

    def clean_avatar(self):
        return clean_photo(self.cleaned_data.get("avatar"), 512)


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["body", "topic", "image", "image_alt", "source_url"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 3, "placeholder": "O que está acontecendo no campus?"}),
            "image_alt": forms.TextInput(attrs={"placeholder": "Descreva o que aparece na imagem"}),
            "source_url": forms.URLInput(attrs={"placeholder": "https://"}),
        }

    def clean_image(self):
        return clean_photo(self.cleaned_data.get("image"), 1800)

    def clean_source_url(self):
        url = self.cleaned_data["source_url"]
        if url:
            URLValidator(schemes=["http", "https"])(url)
        return url

    def clean(self):
        cleaned = super().clean()
        if not self.errors and not (cleaned.get("body") or cleaned.get("image") or
                                    cleaned.get("source_url") or self.instance.demo_image):
            raise forms.ValidationError("Escreva algo, anexe uma imagem ou inclua um link.")
        if cleaned.get("image") and not cleaned.get("image_alt") and not self.has_error("image_alt"):
            self.add_error("image_alt", "Descreva a imagem para quem usa leitor de tela.")
        return cleaned


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {"body": forms.TextInput(attrs={"placeholder": "Escreva um comentário"})}


class MessageForm(forms.ModelForm):
    class Meta:
        model = DirectMessage
        fields = ["body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 2, "placeholder": "Escreva sua mensagem"})}


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ["reason"]
        widgets = {"reason": forms.Textarea(attrs={"rows": 3})}
