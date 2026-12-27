from pathlib import Path
from tempfile import TemporaryDirectory
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings


class UploadTests(SimpleTestCase):
    def setUp(self):
        self.media = TemporaryDirectory()
        self.addCleanup(self.media.cleanup)
        settings = override_settings(MEDIA_ROOT=self.media.name)
        settings.enable()
        self.addCleanup(settings.disable)

    def test_get_label(self):
        response = self.client.get("/upload")
        self.assertContains(response, 'label for="image-file"')
        self.assertContains(response, "Upload file")

    def test_missing(self):
        response = self.client.post("/upload")
        self.assertContains(response, "Choose a non-empty file", status_code=400)
        self.assertEqual(list(Path(self.media.name).iterdir()), [])

    def test_empty(self):
        response = self.client.post("/upload", {"image_file": SimpleUploadedFile("empty.txt", b"")})
        self.assertContains(response, 'aria-describedby="upload-error"', status_code=400)
        self.assertEqual(list(Path(self.media.name).iterdir()), [])

    def test_valid_and_duplicate(self):
        for data in (b"first", b"second"):
            response = self.client.post("/upload", {"image_file": SimpleUploadedFile("sample.txt", data)})
            self.assertContains(response, "File uploaded successfully")
        self.assertEqual(sorted(p.read_bytes() for p in Path(self.media.name).iterdir()), [b"first", b"second"])
