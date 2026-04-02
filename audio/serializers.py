from rest_framework import serializers
from .models import AudioFile

class AudioFileSerializer(serializers.ModelSerializer):
    cleaned_url = serializers.SerializerMethodField()

    class Meta:
        model = AudioFile
        fields = ['id', 'original_file', 'cleaned_file', 'cleaned_url', 'uploaded_at', 'status']

    def get_cleaned_url(self, obj):
        if obj.cleaned_file:
            return obj.cleaned_file.url
        return None