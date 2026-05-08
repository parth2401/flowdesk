from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    company_name = serializers.CharField(max_length=150)
    subdomain    = serializers.CharField(max_length=50)
    email        = serializers.EmailField()
    password     = serializers.CharField(min_length=8, write_only=True)
    first_name   = serializers.CharField(max_length=50)
    last_name    = serializers.CharField(max_length=50)

    def validate_subdomain(self, value):
        import re
        value = value.lower().strip()
        if not re.match(r'^[a-z0-9][a-z0-9\-]{1,30}[a-z0-9]$', value):
            raise serializers.ValidationError(
                'Subdomain must be 3-32 characters, only letters, numbers and hyphens.'
            )
        from tenants.models import Tenant
        if Tenant.objects.filter(schema_name=value).exists():
            raise serializers.ValidationError('This subdomain is already taken.')
        return value

    def validate_email(self, value):
        from tenants.models import Tenant
        if Tenant.objects.filter(owner_email=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value


class LoginSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    password = serializers.CharField(write_only=True)