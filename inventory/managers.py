from django.db import models

class TenantManager(models.Manager):
    # இன்டர்வியூ லெவல் மல்டி-டெனென்ட் ஃபில்டரிங் லாஜிக்
    def get_queryset(self):
        # super().get_queryset() என்பது Django-வின் இயல்பான குவெரியை எடுக்கும்
        return super().get_queryset()