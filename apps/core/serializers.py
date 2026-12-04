from rest_framework import serializers
from .models import EspecialidadOdontologica, TratamientoOdontologico


class EspecialidadOdontologicaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EspecialidadOdontologica
        fields = '__all__'


class TratamientoOdontologicoSerializer(serializers.ModelSerializer):
    especialidad_nombre = serializers.CharField(
        source='especialidad.nombre',
        read_only=True
    )

    class Meta:
        model = TratamientoOdontologico
        fields = '__all__'
