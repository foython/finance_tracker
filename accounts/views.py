from django.shortcuts import render
from .models import CustomUser
from .serializers import CustomUserSerializer, loginSerializer, RefreshTokenSerializer
from drf_spectacular.utils import extend_schema, PolymorphicProxySerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate


@extend_schema(tags=['Accounts'], request=CustomUserSerializer)
@api_view(['POST'])
@permission_classes([AllowAny])
def normal_register(request):    
    email = request.data.get('email')
    password = request.data.get('password')
    role = request.data.get('role')
 
    if not all([email, password, role]):
        return Response(
            {"Message": "Email, Password, and Role are mandatory fields."},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    valid_types = [choice[0] for choice in CustomUser.ROLE_CHOICES]    
    if role not in valid_types:
        return Response(
            {"Message": f"Invalid role provided. Must be one of: {', '.join(valid_types)}."},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = CustomUser.objects.filter(username=email).first()

    if user:                  
            return Response(
                {"Message": "The email is already registered please use a different email."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
    try:        
        user = CustomUser.objects.create_user(
            username=email,
            email=email,
            password=password,
            role=role  
        )       
        
        return Response(
            {'Message': 'User registered successfully.'},
            status=status.HTTP_201_CREATED
        )
    except Exception as e:
        return Response(
            {"Message": f"An unexpected error occurred during registration: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
        

@extend_schema(tags=['Accounts'], request=loginSerializer)
@api_view(['POST'])
@permission_classes([AllowAny])
def normal_login(request):
    email = request.data.get('email')
    password = request.data.get('password')    

    if not email or not password:
        return Response({"Message": "Both Username and password are required."}, status=status.HTTP_400_BAD_REQUEST)
    
    
    user_instance = CustomUser.objects.filter(username=email).first() 

    if not user_instance:
         return Response({"Message": "Invalid credentials or user not found."}, status=status.HTTP_401_UNAUTHORIZED)
    
  
    user = authenticate(username=email, password=password)
    
    if user is not None:
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        
        return Response({
            'refresh': str(refresh),
            'access': str(access_token),          
            'user_profile': CustomUserSerializer(user).data
        }, status=status.HTTP_200_OK)
    else:        
        return Response({"Message": "Invalid password."}, status=status.HTTP_401_UNAUTHORIZED)


@extend_schema(tags=['Accounts'], request=RefreshTokenSerializer, responses={'access': 'string'})
@api_view(['POST'])
@permission_classes([AllowAny])
def token_refresh(request):
    serializer = RefreshTokenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    refresh_token = serializer.validated_data['refresh']
    
    try:
        refresh = RefreshToken(refresh_token)
        access_token = refresh.access_token
        return Response({
            'access': str(access_token),
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"Message": "Invalid refresh token."}, status=status.HTTP_401_UNAUTHORIZED)
   