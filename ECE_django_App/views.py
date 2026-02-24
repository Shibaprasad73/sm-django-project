from django.shortcuts import render,redirect, get_object_or_404
from .models import Student, Product
from django.db.models import Q
from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.response import Response
from .serializer import ProductSerializer
# Create your views here.
#for HTML Pages
def homepage(request):
    return render(request, 'index.html')
def aboutuspage(request):
    return render(request, 'aboutus.html')

def loginform(request):
    return render(request, 'login.html')

def home2(request):
    return render(request, 'home.html')
def product_page(request):
    return render(request, 'product.html')
def search_page(request):
    return render(request, 'search.html')
def modify_page(request):
    return render(request, 'modify.html')

    

# Logical Functions

# Data Insert
def user_register(request):
    if request.method == "POST":
        Student.objects.create(
            name = request.POST.get('fname'),
            email = request.POST.get('email'),
            password = request.POST.get('password'),
            college = request.POST.get('college')
        )
        return render(request, 'login.html')
    return render(request, 'index.html')


# User Login
def user_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            student = Student.objects.get(email = email, password = password)
            request.session['email'] = student.email
            request.session['student_id'] = student.id
            #return render(request, 'home.html')
            return redirect('/afterlogin')
        except Student.DoesNotExist:
            return render(request, 'login.html', {'error': 'Invalid Credentials'})
    return render(request, 'login.html')


# User Logout
def logout(request):
    request.session.flush()
    return render(request, 'login.html')


# Session protected Home Page
def afterlogin_home(request):
    if 'student_id' not in request.session:
        return render(request, 'login.html')
    
    student = Student.objects.get(id= request.session['student_id'])
    return render(request,'home.html',{'student':student})

def product(request):
    if request.method == "POST":
        Product.objects.create(
            pname = request.POST.get('pname'),
            bname = request.POST.get('bname'),
            price = request.POST.get('price'),
            
        )
        return render(request, 'product.html')
    return render(request, 'index.html')


#Search Product
def search_product(request):
    query = request.GET.get('q')
    product = []

    if query:
        product = Product.objects.filter(
            Q(pname__icontains=query) | Q(bname__icontains=query)

        )

    return render(request, 'search.html',{'product':product,'query':query})

#Modify Product
def modify_product(request, id):
    product = get_object_or_404(Product, id=id)
    if request.method == "POST":
        product.pname = request.POST.get('pname')
        product.price = request.POST.get('price')

        product.save()
        return redirect('/modify_page')
    return render(request, 'modify.html', {'product':product})

# Delete Product
def delete_product(request,id):
    product = get_object_or_404(Product,id=id)

    product.delete()
    return redirect('/search_product')



#Api Development for Product Model

#Product List creare using api
@api_view(['GET','POST'])
def product_api(request):

    if request.method == 'GET':
        product = Product.objects.all() #store the data into a variable
        serializer = ProductSerializer(product,many = True)
        return Response(serializer.data)
    
    if request.method == 'POST':
        serializer = ProductSerializer(data = request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status = status.HTTP_201_CREATED)
        return Response(serializer.data, status = status.HTTP_400_BAD_REQUEST)
    

@api_view(['GET','PUT','DELETE'])
def product_details(request, id):
    try:
        product = Product.objects.get(id = id)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = ProductSerializer(product, data = request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)


    if request.method == 'DELETE':
        product.delete()
        return Response(status = status.HTTP_204_NO_CONTENT)
        

