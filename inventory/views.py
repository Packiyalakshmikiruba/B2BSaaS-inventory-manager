from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.mail import send_mail
from .models import Order, Product, UserProfile, Company
from django.core.exceptions import ObjectDoesNotExist
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login
from django.contrib.auth.models import User
import json
from django.db import transaction

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        company_name = request.POST.get('company_name')
        company_phone = request.POST.get('company_phone')
        
        # 🌟 பாதுகாப்பு திருத்தம் (Fallback Logic): 
        # ஒருவேளை ஃபார்ம்ல இருந்து டேட்டா வரலனா (None ஆக இருந்தா), அதுவா 'India' மற்றும் 'INR (₹)'னு எடுத்துக்கும்!
        company_country = request.POST.get('company_country') or "India"
        company_currency = request.POST.get('company_currency') or "INR (₹)"
        
        if form.is_valid() and company_name:
            user = form.save()
            
            # 🏢 கம்பெனி ப்ரொஃபைல் உருவாக்குதல்
            company = Company.objects.create(
                name=company_name,
                phone=company_phone,
                country=company_country,
                currency=company_currency
            )
            
            UserProfile.objects.create(user=user, company=company, role='Admin')
            
            auth_login(request, user)
            return redirect('admin_dashboard')
    else:
        form = UserCreationForm()
        
    return render(request, 'signup.html', {'form': form})

@login_required
def admin_dashboard(request):
    try:
        # 🏢 யூசருக்கு புரொஃபைல் இருக்கானு செக் பண்றோம்
        user_profile = request.user.userprofile
        company = user_profile.company
    except ObjectDoesNotExist:
        # 🚨 ஒருவேளை புரொஃபைல் இல்லைனா, வெப்சைட் க்ராஷ் ஆகாம நேரா லாக்அவுட் செஞ்சு சைன்-அப் பக்கத்துக்கு அனுப்பிடும்!
        from django.contrib.auth import logout
        logout(request)
        return redirect('signup')
    # 1. கம்பெனி சார்ந்த டேட்டாவை மட்டும் எடுத்தல்
    products = Product.objects.filter(company=company)
    orders = Order.objects.filter(company=company)
    
    # 2. அனலிட்டிகல் கணக்கீடுகள்
    total_revenue = sum(order.total_amount for order in orders)
    
    low_stock_products = []
    for product in products:
        if product.stock_quantity <= product.low_stock_threshold:
            low_stock_products.append(product)
            
    low_stock_count = len(low_stock_products)
    
    # 📉 3. கிராஃப்-க்காக ஆர்டர் தொகைகளை லிஸ்ட்டாக மாற்றுதல் (Interview Special)
    order_amounts = [float(order.total_amount) for order in orders]
    order_labels = [f"Order #{i+1}" for i in range(len(orders))]
    
    context = {
        'company': company,
        'total_revenue': total_revenue,
        'low_stock_count': low_stock_count,
        'low_stock_products': low_stock_products,
        # json.dumps மூலமாக டேட்டாவை ஜாவாஸ்கிரிப்ட்டுக்கு ஏத்த மாதிரி மாத்துகிறோம்
        'order_amounts': json.dumps(order_amounts),  
        'order_labels': json.dumps(order_labels),    
    }
    return render(request, 'dashboard.html', context)



@login_required
def create_order(request):
    user_profile = request.user.userprofile
    company = user_profile.company
    
  
    products = Product.objects.filter(company=company)
    
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity'))
        
        product = Product.objects.get(id=product_id, company=company)
        
       
        if product.stock_quantity < quantity:
            messages.error(request, f"மன்னிக்கவும்! {product.name}-ல் போதுமான ஸ்டாக் இல்லை. (இருப்பு: {product.stock_quantity})")
            return redirect('create_order')
            
     
        product.stock_quantity -= quantity
        product.save()
        
     
        total_price = product.price * quantity
        
       
        Order.objects.create(company=company, total_amount=total_price)
        
        messages.success(request, f"ஆர்டர் வெற்றிகரமாகச் சேர்க்கப்பட்டது! பில் தொகை: ₹{total_price}")
        return redirect('admin_dashboard') 
        
    return render(request, 'create_order.html', {'products': products})
@login_required
def add_product(request):
    user_profile = request.user.userprofile
    company = user_profile.company
    
    if request.method == 'POST':
        name = request.POST.get('name')
        sku = request.POST.get('sku')
        price = request.POST.get('price')
        stock_quantity = int(request.POST.get('stock_quantity')) # int ஆக மாற்றுகிறோம்
        low_stock_threshold = int(request.POST.get('low_stock_threshold'))
        
        # 🏢 ப்ராடக்ட் உருவாக்குதல்
        product = Product.objects.create(
            company=company,
            name=name,
            sku=sku,
            price=price,
            stock_quantity=stock_quantity,
            low_stock_threshold=low_stock_threshold
        )
        
        # 🚨 தானியங்கி ஈமெயில் எச்சரிக்கை லாஜிக் (Trigger Check)
        if stock_quantity <= low_stock_threshold:
            subject = f"🚨 LOW STOCK ALERT: {name} ({sku})"
            message = f"வணக்கம் அட்மின்,\n\nஉங்களது கடையான '{company.name}'-ல், '{name}' என்ற பொருளின் இருப்பு மிகக் குறைவாக உள்ளது.\n\nதற்போதைய இருப்பு: {stock_quantity} Units\nகுறைந்தபட்ச இருப்பு வரம்பு: {low_stock_threshold} Units\n\nதயவுசெய்து உடனே புதிய ஆர்டர் (Reorder) செய்யவும்.\n\nநன்றி,\nSaaS Inventory Engine"
            recipient_list = [request.user.email] # லாகின் செய்த முதலாளியின் ஈமெயில் ஐடி
            
            # ஜாங்கோ ஈமெயில் ஃபங்ஷன்
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list, fail_silently=True)
            
        return redirect('product_list')
        
    return render(request, 'add_product.html')

# 📋 2. ப்ராடக்ட் மற்றும் ஸ்டாக் விபரங்களை காட்டும் வியூ
@login_required
def product_list(request):
    user_profile = request.user.userprofile
    company = user_profile.company
    
    # தேடல் வசதி (Search functionality)
    query = request.GET.get('q')
    products = Product.objects.filter(company=company)
    
    if query:
        products = products.filter(name__icontains=query)
        
    return render(request, 'product_list.html', {'products': products})
@login_required
def create_order(request):
    user_profile = request.user.userprofile
    company = user_profile.company
    products = Product.objects.filter(company=company)
    
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity'))
        
        # transaction.atomic() ஐ இங்கே பயன்படுத்தவும்
        try:
            with transaction.atomic():
                # select_for_update() மூலம் மற்றவர் இந்த பொருளை ஒரே நேரத்தில் மாற்றாமல் லாக் செய்யப்படுகிறது
                product = Product.objects.select_for_update().get(id=product_id, company=company)
                
                if product.stock_quantity < quantity:
                    messages.error(request, f"போதுமான ஸ்டாக் இல்லை!")
                    return redirect('create_order')
                
                # ஸ்டாக் குறைத்தல்
                product.stock_quantity -= quantity
                product.save()
                
                # ஆர்டர் உருவாக்குதல்
                total_price = product.price * quantity
                Order.objects.create(company=company, total_amount=total_price)
                
            messages.success(request, "ஆர்டர் வெற்றிகரமாக உருவாக்கப்பட்டது!")
            return redirect('admin_dashboard')
            
        except Exception as e:
            messages.error(request, "ஆர்டர் செய்வதில் சிக்கல் ஏற்பட்டது. மீண்டும் முயலவும்.")
            return redirect('create_order')
        
    return render(request, 'create_order.html', {'products': products})