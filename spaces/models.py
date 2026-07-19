from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class Space(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='spaces')
    name = models.CharField(max_length=100, verbose_name="Nom de l'Espace")
    slug = models.SlugField(unique=True, blank=True)
    title = models.CharField(max_length=200, default="Laissez-nous un avis !", verbose_name="Titre du formulaire")
    custom_message = models.TextField(
        default="Merci de partager votre avis. Vos retours nous aident à nous améliorer et aident d'autres clients !",
        verbose_name="Message personnalisé"
    )
    accent_color = models.CharField(max_length=7, default="#6366f1", verbose_name="Couleur d'accentuation (HEX)")
    logo = models.ImageField(upload_to='space_logos/', null=True, blank=True, verbose_name="Logo")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            if not base_slug:
                base_slug = "space"
            slug = base_slug
            counter = 1
            while Space.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Testimonial(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]
    
    space = models.ForeignKey(Space, on_delete=models.CASCADE, related_name='testimonials')
    client_name = models.CharField(max_length=100, verbose_name="Nom complet")
    client_email = models.EmailField(verbose_name="Adresse e-mail")
    client_title_role = models.CharField(max_length=100, blank=True, verbose_name="Poste / Entreprise (ex: CEO chez Acme)")
    client_avatar = models.ImageField(upload_to='client_avatars/', null=True, blank=True, verbose_name="Photo de profil")
    rating = models.IntegerField(choices=RATING_CHOICES, default=5, verbose_name="Note")
    content = models.TextField(verbose_name="Votre témoignage")
    social_link = models.URLField(blank=True, verbose_name="Lien social (LinkedIn, Twitter, etc.)")
    is_approved = models.BooleanField(default=False, verbose_name="Approuvé pour affichage")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client_name} - {self.rating}/5 pour {self.space.name}"
