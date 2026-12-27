from django.shortcuts import render
from django.core.files.storage import FileSystemStorage


def image_upload(request):
    if request.method == "POST":
        image_file = request.FILES.get("image_file")
        if image_file is None or image_file.size == 0:
            return render(request, "upload.html", {
                "error": "Choose a non-empty file to upload."
            }, status=400)
        fs = FileSystemStorage()
        filename = fs.save(image_file.name, image_file)
        return render(request, "upload.html", {
            "image_url": fs.url(filename)
        })
    return render(request, "upload.html")
