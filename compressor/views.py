import os
import time
import uuid

from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, FileResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages

from .lzw import lzw_compress

def format_size(bytes_size):
    """Convert bytes to KB/MB/GB for display."""
    if bytes_size < 1024:
        return f"{bytes_size} B"
    elif bytes_size < 1024**2:
        return f"{bytes_size / 1024:.2f} KB"
    elif bytes_size < 1024**3:
        return f"{bytes_size / (1024**2):.2f} MB"
    else:
        return f"{bytes_size / (1024**3):.2f} GB"

@login_required
def upload_file(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        filename = uploaded_file.name
        content = uploaded_file.read().decode('utf-8', errors='ignore')

        if not (filename.endswith('.json') or filename.endswith('.xml')):
            messages.error(request, "Only .json or .xml files are supported.")
            return render(request, 'compressor/upload.html')

        try:
            start_time = time.time()
            compressed = lzw_compress(content)
            end_time = time.time()

            compression_ratio = round((len(compressed) / len(content)) * 100, 2)
            compression_time = round(end_time - start_time, 4)

            # Save to a file
            unique_id = str(uuid.uuid4())
            compressed_filename = f"{unique_id}.lzw"
            compressed_path = os.path.join(settings.MEDIA_ROOT, compressed_filename)

            with open(compressed_path, 'w') as f:
                f.write(compressed)

            return render(request, 'compressor/result.html', {
                'filename': filename,
                'original_size': format_size(len(content.encode('utf-8'))),
                'compressed_size': format_size(len(compressed.encode('utf-8'))),
                'compression_ratio': compression_ratio,
                'compression_time': compression_time,
                'compressed_preview': compressed[:100],
                'download_filename': compressed_filename
            })

        except Exception as e:
            messages.error(request, f"Compression failed: {str(e)}")
            return render(request, 'compressor/upload.html')

    return render(request, 'compressor/upload.html')

# ✅ REGISTER VIEW
def register_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, 'You are already registered. Please log in.')
            return redirect('login')

        user = User.objects.create_user(username=username, password=password)
        user.save()
        messages.success(request, 'Registration successful. Please log in.')
        return redirect('login')

    return render(request, 'compressor/register.html')

# ✅ LOGIN VIEW
def login_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        if not User.objects.filter(username=username).exists():
            messages.error(request, 'This user is not registered. Please register before logging in.')
            return redirect('register')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('upload')
        else:
            messages.error(request, 'Invalid login credentials.')

    return render(request, 'compressor/login.html')

# ✅ LOGOUT VIEW
def logout_user(request):
    logout(request)
    return redirect('login')

# ✅ DOWNLOAD COMPRESSED FILE VIEW
@login_required
def download_compressed_file(request, filename):
    file_path = os.path.join(settings.MEDIA_ROOT, filename)
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=filename)
    else:
        messages.error(request, "File not found.")
        return redirect('upload')
