from django.urls import path
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views # ⚠️ இது கண்டிப்பா இருக்கணும்
from . import views
from django.urls import path, include

urlpatterns = [
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('i18n/', include('django.conf.urls.i18n')),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('order/new/', views.create_order, name='create_order'),    
    path('login/', auth_views.LoginView.as_view(template_name='login.html', redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('products/', views.product_list, name='product_list'), # ஸ்டாக் பார்க்க
    path('products/add/', views.add_product, name='add_product'),
    path('signup/', views.signup_view, name='signup'),
]