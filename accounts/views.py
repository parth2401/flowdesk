from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django_tenants.utils import schema_context
from tenants.models import Tenant, Domain
from .serializers import RegisterSerializer, LoginSerializer

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh), 
        'access': str(refresh.access_token),
    }
    
class RegisterView(APIView): 
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST) 
        
        data = serializer.validated_data 
        company_name = data['company_name']
        subdomain = data['subdomain']
        email = data['email']
        password = data['password']
        first_name = data['first_name'] 
        last_name = data['last_name']
        
        tenant = Tenant.objects.create(
            schema_name = subdomain,
            name = company_name,
            owner_email = email,
            plan = 'trial',
        )
        
        Domain.objects.create (
            domain = f'{subdomain}.localhost',
            tenant = tenant,
            is_primary = True,
        )
        
        with schema_context(subdomain):
            user = User.objects.create_user(
                username = email,
                email = email,
                password = password,
                first_name = first_name,
                last_name = last_name,
            )
        tokens = get_tokens_for_user(user)
        
        return Response({
            'message': 'Workspace created successfully!',
            'subdomain': subdomain,
            'access_url': f'http://{subdomain}.localhost:8000/',
            'tokens': tokens,
        }, status = status.HTTP_201_CREATED )
        
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email    = serializer.validated_data['email']
        password = serializer.validated_data['password']

        # Find which tenant this email belongs to
        from tenants.models import Tenant
        try:
            tenant = Tenant.objects.get(owner_email=email)
        except Tenant.DoesNotExist:
            return Response(
                {'error': 'Invalid email or password.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Authenticate inside the correct tenant schema
        with schema_context(tenant.schema_name):
            user = authenticate(request, username=email, password=password)

            if user is None:
                return Response(
                    {'error': 'Invalid email or password.'},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            if not user.is_active:
                return Response(
                    {'error': 'This account has been deactivated.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            tokens = get_tokens_for_user(user)

            return Response({
                'message': 'Login successful.',
                'user': {
                    'id':         user.id,
                    'email':      user.email,
                    'first_name': user.first_name,
                    'last_name':  user.last_name,
                },
                'tokens': tokens,
            }, status=status.HTTP_200_OK)         
        
class LogoutView(APIView):
    
    def post(self, request): 
        try: 
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()            
            return Response(
                {'message': 'Log out successful.'},
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {'error': 'Invalid token.'},
                status=status.HTTP_400_BAD_REQUEST
            )    
class MeView(APIView):
    
    def get(self, request):
        user = request.user
        return Response(
            {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'is_staff': user.is_staff,
            })            