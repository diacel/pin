from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from .forms import RegisterForm, PostForm
from .models import Post
from django.contrib.auth.decorators import login_required
import uuid

def home(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'board/home.html', {'posts': posts})

def upload_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            
            if request.user.is_authenticated:
                post.user = request.user
                post.save()
                return redirect('home')
            else:
                if 'anon_id' not in request.session:
                    request.session['anon_id'] = str(uuid.uuid4())
                
                current_anon_id = request.session['anon_id']
                
                count = Post.objects.filter(anon_id=current_anon_id).count()
                
                if count >= 1:
                    return render(request, 'board/upload.html', {
                        'form': form, 
                        'error': 'Анонимы могут загрузить только 1 фото! Зарегистрируйтесь, чтобы постить больше.'
                    })
                
                post.anon_id = current_anon_id
                post.save()
                return redirect('home')
    else:
        form = PostForm()
    
    return render(request, 'board/upload.html', {'form': form})

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'board/register.html', {'form': form})

@login_required
def profile(request):
    posts = Post.objects.filter(user=request.user)
    return render(request, 'board/profile.html', {'posts': posts})

def user_logout(request):
    logout(request)
    return redirect('home')