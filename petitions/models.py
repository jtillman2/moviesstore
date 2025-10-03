from django.db import models

# Create your models here.
from django.conf import settings
from django.db import models
from django.utils.text import slugify
from django.urls import reverse

User = settings.AUTH_USER_MODEL

class Petition(models.Model):
    title = models.CharField(max_length=200, help_text="Proposed movie title")
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="petitions")
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            i = 2
            while Petition.objects.filter(slug=slug).exists():
                slug = f"{base}-{i}"
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def votes_count(self):
        return self.votes.count()

    def get_absolute_url(self):
        return reverse("petitions.detail", kwargs={"slug": self.slug})


class PetitionVote(models.Model):
    petition = models.ForeignKey(Petition, on_delete=models.CASCADE, related_name="votes")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="petition_votes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("petition", "user")
        indexes = [models.Index(fields=["petition", "user"])]

    def __str__(self):
        return f"{self.user} → {self.petition}"
