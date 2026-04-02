import os
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from .models import AudioFile
from .serializers import AudioFileSerializer
from .utils import clean_audio
import uuid

# ==================== CHEKLOVLAR ====================
MAX_FILE_SIZE_MB = 50  # Maksimal fayl hajmi (MB)
MAX_DURATION_SECONDS = 600  # Maksimal audio uzunligi (5 daqiqa)

ALLOWED_FORMATS = {
    'audio/wav': 'wav',
    'audio/wave': 'wav',
    'audio/x-wav': 'wav',
    'audio/mpeg': 'mp3',
    'audio/mp3': 'mp3',
    'audio/mp4': 'm4a',
    'audio/x-m4a': 'm4a',
    'audio/m4a': 'm4a'
}


class AudioCleanView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        if 'audio' not in request.FILES:
            return Response({"error": "Audio fayl yuklanmadi."}, status=status.HTTP_400_BAD_REQUEST)

        audio_file = request.FILES['audio']
        original_name = audio_file.name
        file_size_mb = audio_file.size / (1024 * 1024)

        # 1. Hajm cheklovi
        if file_size_mb > MAX_FILE_SIZE_MB:
            return Response({
                "error": f"Fayl hajmi juda katta! Maksimal {MAX_FILE_SIZE_MB} MB ruxsat etilgan. Sizning faylingiz: {file_size_mb:.2f} MB"
            }, status=status.HTTP_400_BAD_REQUEST)

        # 2. Format cheklovi
        content_type = audio_file.content_type or ""
        if content_type not in ALLOWED_FORMATS:
            return Response({
                "error": f"Qo'llab-quvvatlanmaydigan format: {content_type}. Faqat .wav, .mp3, .m4a qabul qilinadi."
            }, status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

        # 3. Audio uzunligini tekshirish (vaqt cheklovi)
        try:
            import torchaudio
            waveform, sr = torchaudio.load(audio_file)
            duration = waveform.shape[1] / sr

            if duration > MAX_DURATION_SECONDS:
                return Response({
                    "error": f"Audio uzunligi juda katta! Maksimal {MAX_DURATION_SECONDS} soniya (5 daqiqa) ruxsat etilgan. Sizning audio: {duration:.1f} soniya"
                }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                "error": "Audio faylni o'qishda xatolik yuz berdi. Fayl buzilgan bo'lishi mumkin."
            }, status=status.HTTP_400_BAD_REQUEST)

        # Faylni saqlash va ishlash
        instance = AudioFile.objects.create(original_file=audio_file)

        input_path = instance.original_file.path
        output_filename = f"cleaned_{uuid.uuid4().hex}.wav"
        output_path = os.path.join(settings.MEDIA_ROOT, 'cleaned', output_filename)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        try:
            print(f"🔄 Tozalash boshlandi: {original_name} ({duration:.1f}s)")
            clean_audio(input_path, output_path)
            print("✅ Tozalash tugadi!")

            instance.cleaned_file.name = f"cleaned/{output_filename}"
            instance.status = "done"
            instance.save()

            serializer = AudioFileSerializer(instance)

            return Response({
                "message": "✅ Audio muvaffaqiyatli tozalandi!",
                "original_filename": original_name,
                "duration": round(duration, 1),
                "cleaned_url": request.build_absolute_uri(serializer.data['cleaned_url']),
                "original_url": request.build_absolute_uri(instance.original_file.url)
            }, status=status.HTTP_200_OK)

        except Exception as e:
            instance.status = "error"
            instance.save()
            return Response({
                "error": "Tozalash jarayonida xatolik yuz berdi.",
                "detail": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)