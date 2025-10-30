"""
Serializers para autenticación
Define la estructura de datos para login y registro
"""

from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    """Serializer para petición de login"""
    email = serializers.EmailField(
        required=True,
        help_text="Email del usuario"
    )
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
        help_text="Contraseña del usuario"
    )


class RegisterSerializer(serializers.Serializer):
    """Serializer para registro de nuevo usuario"""
    email = serializers.EmailField(
        required=True,
        help_text="Email del usuario (debe ser único)"
    )
    password = serializers.CharField(
        required=True,
        write_only=True,
        min_length=8,
        style={'input_type': 'password'},
        help_text="Contraseña (mínimo 8 caracteres)"
    )
    password_confirm = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
        help_text="Confirmación de contraseña"
    )
    full_name = serializers.CharField(
        required=True,
        max_length=100,
        help_text="Nombre completo del usuario"
    )
    
    def validate(self, data):
        """Valida que las contraseñas coincidan"""
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'Las contraseñas no coinciden'
            })
        return data


class TokenResponseSerializer(serializers.Serializer):
    """Serializer para respuesta con token"""
    token = serializers.CharField(
        help_text="Token JWT para autenticación"
    )
    user = serializers.DictField(
        help_text="Información del usuario"
    )
    expires_in = serializers.IntegerField(
        help_text="Horas de validez del token"
    )


class UserSerializer(serializers.Serializer):
    """Serializer para información de usuario"""
    id = serializers.CharField(read_only=True)
    email = serializers.EmailField()
    full_name = serializers.CharField()
    role = serializers.CharField()
    is_active = serializers.BooleanField()
    created_at = serializers.DateTimeField(read_only=True)