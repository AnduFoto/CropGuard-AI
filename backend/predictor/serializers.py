from rest_framework import serializers
from rest_framework import serializers
from .models import PredictionHistory

class ImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField()



class PredictionHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictionHistory
        fields = "__all__"