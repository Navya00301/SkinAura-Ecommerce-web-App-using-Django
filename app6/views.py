from django.shortcuts import render
from django.http import HttpResponse
from .models import Product
def home(request):
    return render(request,'home-02.html')

# def login(request):
#     return render(request,'login.html')

# def register(request):
#     return render(request,'register.html')

def forgotpassword(request):
    return render(request,'forgotpassword.html')

def resetpassword(request):
    return render(request,'reset-password.html')

def shopingcart(request):
    return render(request,'shoping-cart.html')

def product(request):
    products =Product.objects.all()
    return render(request,'product.html',{'products':products})

def about(request):
    return render(request,'about.html')

def contact(request):
    return render(request,'contact.html')

def confirmation(request):
    return render(request,'confirmation.html')





from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib import messages

def register(request):
    if request.method =="POST":
        username=request.POST.get('username')
        email=request.POST.get('email')
        password=request.POST.get('password')
        confirm_password=request.POST.get('confirmpassword')

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('register') 

        if User.objects.filter(username=username).exists():
            messages.error(request,"Username already exists")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request,"Email already exists")
            return redirect('register')

        user= User.objects.create_user(
        username=username,
        email=email,
        password=password
        )
        user.save()
        messages.success(request,"Account created successfully")
        return redirect('login')
    return render(request,'register.html')


from django.contrib.auth import authenticate,login

def user_login(request):
    if request.method=="POST" :
        username=request.POST.get('username')
        password=request.POST.get('password')

        user=authenticate(request,username=username,password=password)

        if user is not None:
            login(request,user)
            return redirect('home')
        else:
            messages.error(request,"Invalid username or password")
            return redirect('login')
    return render(request,'login.html')

from django.shortcuts import get_object_or_404

def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'product_detail.html', {'product': product})

from django.contrib.auth.decorators import login_required

from django.shortcuts import render,redirect,get_object_or_404
from .models import Product,Cart,Cartitem
@login_required(login_url='login')
def add_to_cart(request,product_id):
    product= get_object_or_404(Product,id=product_id)
    cart, created= Cart.objects.get_or_create(user=request.user)

    item, created = Cartitem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        item.quantity +=1

    item.save()
    return redirect('cart')
@login_required(login_url='login')
def update_cart_item(request,item_id):
    item=get_object_or_404(
        Cartitem,
        id=item_id,
        cart__user=request.user
    )    

    if request.method =="POST":
        qty=int(request.POST.get('quantity',1))

        if qty>0:
            item.quantity=qty
            item.save()
        else:
            item.delete()

        return redirect('cart')
@login_required(login_url='login')
def cart_view(request):
    cart,created= Cart.objects.get_or_create(user=request.user)
    cart_items= Cartitem.objects.filter(cart=cart)

    return render(request, 'shoping-cart.html',{
        'cart':cart,
        'cart_items':cart_items
    })
def remove_item(request,id):
    item=get_object_or_404(Cartitem,id=id)
    item.delete()
    return redirect('cart')

from django.contrib.auth import logout

from django.shortcuts import redirect

import razorpay
from django.conf import settings
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from .models import Cart,Cartitem,Order,OrderItem

# @login_required(login_url='login')
# def checkout(request):
#     cart=get_object_or_404(Cart, user=request.user)
#     cart_items=Cartitem.objects.filter(cart=cart)

#     if not cart_items.exists():
#         return redirect('cart')
    
#     total= sum(item.product.price * item.quantity for item in cart_items)
#     delivery_charge=50
#     grand_total=total+delivery_charge


#     if request.method == "POST":
#         order=Order.objects.create(
#                 user=request.user,
#                 first_name=request.POST.get('first_name'),
#                 last_name=request.POST.get('last_name'),
#                 Street_address=request.POST.get('street_address'),
#                 city=request.POST.get('city'),
#                 state=request.POST.get('state'),
#                 zip_code=request.POST.get('zip_code'),
#                 country=request.POST.get('country'),
#                 email_address=request.POST.get('email_address'),
#                 phone=request.POST.get('phone'),
#                 total_amount=grand_total

#         )

#         for item in cart_items:
#             OrderItem.objects.create(
#                 order=order,
#                 product=item.product,
#                 quantity=item.quantity,
#                 price=item.product.price
#             )

        
#         cart_items.delete()

      
#         client = razorpay.Client(
#             auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
#         )
#         payment = client.order.create({
#             "amount": int(grand_total * 100),
#             "currency": "INR",
#             "payment_capture": 1
#         })
#         order.razorpay_order_id = payment['id']
#         order.save()

#         return render(request,'payment.html', {
#             'order':order,
#             'order_items':order.orderitem_set.all(),
#             'razorpay_key':settings.RAZORPAY_KEY_ID,
#             'amount':int(grand_total * 100)
#         })
#     return render(request, 'checkout.html',{
#         'cart_items': cart_items,
#         'total': total,
#         'delivery_charge': delivery_charge
#     })


@login_required(login_url='login')
def checkout(request):
    product_id = request.GET.get('product_id')

    # 👉 BUY NOW FLOW
    if product_id:
        product = get_object_or_404(Product, id=product_id)
        cart_items = [{
            'product': product,
            'quantity': 1
        }]
        is_buy_now = True

    # 👉 CART FLOW
    else:
        cart = get_object_or_404(Cart, user=request.user)
        cart_items = Cartitem.objects.filter(cart=cart)

        if not cart_items.exists():
            return redirect('cart')

        is_buy_now = False

    # ✅ TOTAL CALCULATION
    total = sum(
        item['product'].price * item['quantity']
        if isinstance(item, dict)
        else item.product.price * item.quantity
        for item in cart_items
    )

    delivery_charge = 50
    grand_total = total + delivery_charge

    # ✅ ORDER CREATION
    if request.method == "POST":
        order = Order.objects.create(
            user=request.user,
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            Street_address=request.POST.get('street_address'),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            zip_code=request.POST.get('zip_code'),
            country=request.POST.get('country'),
            email_address=request.POST.get('email_address'),
            phone=request.POST.get('phone'),
            total_amount=grand_total
        )

        for item in cart_items:
            if isinstance(item, dict):  # BUY NOW
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    quantity=item['quantity'],
                    price=item['product'].price
                )
            else:  # CART
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

        # ❗ Only clear cart if normal cart checkout
        if not is_buy_now:
            cart_items.delete()

        # Razorpay
        client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
        payment = client.order.create({
            "amount": int(grand_total * 100),
            "currency": "INR",
            "payment_capture": 1
        })

        order.razorpay_order_id = payment['id']
        order.save()

        return render(request, 'payment.html', {
            'order': order,
            'order_items': order.orderitem_set.all(),
            'razorpay_key': settings.RAZORPAY_KEY_ID,
            'amount': int(grand_total * 100)
        })

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'delivery_charge': delivery_charge
    })
@csrf_exempt
@login_required(login_url='login')
def payment_success(request):
    if request.method == "POST":
        razorpay_order_id= request.POST.get('razorpay_order_id')
        razorpay_payment_id= request.POST.get('razorpay_payment_id')
        razorpay_signature=request.POST.get('razorpay_signature')

        order=get_object_or_404(Order,razorpay_order_id=razorpay_order_id)

        client=razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })

            order.is_paid=True
            order.razorpay_payment_id= razorpay_payment_id
            order.save()

            return redirect('order_success')
        except:
            return redirect('payment_failed')
@login_required(login_url='login')
def payment_page(request,order_id):

            return render(request,'payment.html',{
                'order':Order,
                'razorpay_key': settings.RAZORPAY_KEY_ID,
                'amount':int(Order.total_amount * 100)
            })
@login_required(login_url='login')
def order_success(request):
            order= Order.objects.filter(user=request.user,is_paid=True).last()
            return render(request, 'success.html',{'order':order})
        
def payment_failed(request):
            return render(request, 'failed.html', {'message': "Your payment was not completed."})

def user_logout(request):
    logout(request)
    return redirect('login')
