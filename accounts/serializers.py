from rest_framework import serializers
from .models import CustomUser



class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'email', 'password', 'role')
        read_only_fields = ('username',)
        extra_kwargs = {
            'password': {'write_only': True}, 
        }
        
        
class loginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(max_length=25)


class RefreshTokenSerializer(serializers.Serializer):
    refresh = serializers.CharField()