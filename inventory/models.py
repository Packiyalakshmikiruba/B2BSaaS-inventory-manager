from django.db import models
from django.contrib.auth.models import User
from .managers import TenantManager

class Company(models.Model):
    name = models.CharField(max_length=255)
  
    phone = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, default="India")
    currency = models.CharField(max_length=10, default="INR (₹)")
    created_at = models.DateTimeField(auto_now_add=True)

    def __string__(self):
        return self.name

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('Admin', 'Admin'),
        ('Manager', 'Inventory Manager'),
        ('Staff', 'Billing Staff'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Staff')

    def __str__(self):
        return f"{self.user.username} - {self.role} ({self.company.name})"


from django.db import models
from .managers import TenantManager # மேனேஜரை இம்போர்ட் செய்கிறோம்

class Product(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    sku = models.CharField(max_length=50, db_index=True)
    name = models.CharField(max_length=200)
    stock_quantity = models.IntegerField()
    low_stock_threshold = models.IntegerField(default=10)
    price = models.DecimalField(max_digits=12, decimal_places=2)

    # ❌ தப்பு: objects = TenantManager() 
    #  சரி: அடைப்புக்குறி ( ) இல்லாமல் தான் கொடுக்க வேண்டும்
    objects = TenantManager() 

    class Meta:
        unique_together = ('company', 'sku')


class Order(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"Order #{self.id} - {self.company.name}"