from django.contrib import admin
from .models import Company, UserProfile, Product, Order

# நம்ம இன்டர்வியூ லெவல் மாடல்களை அட்மின் பேனலில் பதிவு செய்கிறோம்
admin.site.register(Company)
admin.site.register(UserProfile)
admin.site.register(Product)
admin.site.register(Order)