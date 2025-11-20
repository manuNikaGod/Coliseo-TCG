from datetime import datetime
from typing import List, Tuple

def hay_solapamiento(inicio1: datetime, fin1: datetime, inicio2: datetime, fin2: datetime) -> bool:
    """
    Verifica si dos intervalos de tiempo se solapan CORREGIDO
    """
    # Si algún evento empieza ANTES de que termine el otro, HAY SOLAPAMIENTO
    return (inicio1 < fin2) and (fin1 > inicio2)

def verificar_disponibilidad_general(eventos_existentes, nuevo_inicio: datetime, nuevo_fin: datetime, evento_actual=None) -> Tuple[bool, str]:
    """
    EVITA SOLAPAMIENTO GENERAL
    """
    eventos_en_conflicto = []
    
    for evento_existente in eventos_existentes:
        # Si estamos editando un evento existente, no lo comparemos consigo mismo
        if evento_actual and evento_existente.id == evento_actual.id:
            continue
            
        # VERIFICAR SOLAPAMIENTO DE HORARIO
        if hay_solapamiento(evento_existente.inicio, evento_existente.fin, nuevo_inicio, nuevo_fin):
            eventos_en_conflicto.append(evento_existente)
    
    # Si hay eventos en conflicto, NO permitir crear el nuevo evento
    if eventos_en_conflicto:
        mensaje = f"❌ CONFLICTO DE HORARIO - Ya existe un evento en ese horario\n\n"
        mensaje += "Eventos existentes:\n"
        for evento in eventos_en_conflicto[:3]: 
            mensaje += f"• {evento.nombre} ({evento.inicio.strftime('%H:%M')}-{evento.fin.strftime('%H:%M')})\n"
        
        if len(eventos_en_conflicto) > 3:
            mensaje += f"... y {len(eventos_en_conflicto) - 3} más\n"
        
        return False, mensaje
    
    return True, "✅ Horario disponible"


def verificar_disponibilidad_recurso(recurso, nuevo_inicio: datetime, nuevo_fin: datetime, evento_actual=None) -> Tuple[bool, str]:
    """
    Verifica si un recurso está disponible en un horario específico CORREGIDO
    """
    unidades_ocupadas = 0
    eventos_conflicto = []
    
    for evento in recurso.eventos_asignados:
        # Si estamos editando un evento, no lo contemos contra sí mismo
        if evento_actual and evento.id == evento_actual.id:
            continue
            
        if hay_solapamiento(evento.inicio, evento.fin, nuevo_inicio, nuevo_fin):
            unidades_ocupadas += 1
            eventos_conflicto.append(evento.nombre)
    
    # Verificar si hay suficientes unidades disponibles
    if unidades_ocupadas >= recurso.cantidad:
        mensaje = f"❌ '{recurso.nombre}' no tiene unidades libres "
        mensaje += f"(ocupadas: {unidades_ocupadas}/{recurso.cantidad})"
        if eventos_conflicto:
            mensaje += f"\n   Eventos en conflicto: {', '.join(eventos_conflicto[:3])}"  # Mostrar solo primeros 3
        return False, mensaje
    
    return True, f"✅ Recurso disponible ({recurso.cantidad - unidades_ocupadas} de {recurso.cantidad} libres)"

def verificar_disponibilidad_recursos(recursos: List, nuevo_inicio: datetime, nuevo_fin: datetime, evento_actual=None) -> Tuple[bool, str]:
    """
    Verifica la disponibilidad de todos los recursos solicitados - CORREGIDA
    Ahora cuenta CORRECTAMENTE las unidades solicitadas vs disponibles
    """
    # PASO 1: Contar cuántas unidades de CADA recurso estamos solicitando
    recursos_contados = {}
    for recurso in recursos:
        if recurso.id not in recursos_contados:
            recursos_contados[recurso.id] = {
                'recurso': recurso,
                'solicitadas': 0
            }
        recursos_contados[recurso.id]['solicitadas'] += 1
    
    # PASO 2: Para cada tipo de recurso, verificar disponibilidad
    for recurso_id, datos in recursos_contados.items():
        recurso = datos['recurso']
        unidades_solicitadas = datos['solicitadas']
        
        # Contar cuántas unidades están ocupadas en este horario
        unidades_ocupadas = 0
        eventos_conflicto = []
        
        for evento_existente in recurso.eventos_asignados:
            # Si estamos editando un evento existente, no lo comparemos consigo mismo
            if evento_actual and evento_existente.id == evento_actual.id:
                continue
                
            # VERIFICAR SOLAPAMIENTO
            if hay_solapamiento(evento_existente.inicio, evento_existente.fin, nuevo_inicio, nuevo_fin):
                unidades_ocupadas += 1
                if evento_existente not in eventos_conflicto:
                    eventos_conflicto.append(evento_existente)
        
        # Calcular unidades realmente disponibles
        unidades_disponibles = recurso.cantidad - unidades_ocupadas
        
        # VERIFICAR SI HAY SUFICIENTES UNIDADES
        if unidades_solicitadas > unidades_disponibles:
            mensaje = f"❌ No hay suficientes '{recurso.nombre}'\n"
            mensaje += f"   Solicitadas: {unidades_solicitadas}, Disponibles: {unidades_disponibles}/{recurso.cantidad}\n"
            
            if eventos_conflicto:
                mensaje += f"   Eventos en conflicto:\n"
                for evento in eventos_conflicto[:2]:  # Mostrar solo 2 eventos
                    mensaje += f"   • {evento.nombre} ({evento.inicio.strftime('%H:%M')}-{evento.fin.strftime('%H:%M')})\n"
            
            return False, mensaje
    
    return True, "✅ Todos los recursos disponibles en ese horario"

def serializar_evento(evento):
    """Convierte un evento a diccionario para JSON"""
    return {
        'id': evento.id,
        'nombre': evento.nombre,
        'tipo': evento.tipo,
        'inicio': evento.inicio.isoformat(),
        'fin': evento.fin.isoformat(),
        'recursos_ids': [recurso.id for recurso in evento.recursos]
    }

def deserializar_evento(datos, recursos):
    """Convierte diccionario a objeto Evento CORREGIDO"""
    from models import Evento
    evento = Evento(
        datos['id'],
        datos['nombre'],
        datos['tipo'],
        datetime.fromisoformat(datos['inicio']),
        datetime.fromisoformat(datos['fin'])
    )
    
    # Reconstruir la lista de recursos
    for recurso_id in datos['recursos_ids']:
        for recurso in recursos:
            if recurso.id == recurso_id:
                evento.recursos.append(recurso)
                break
    
    return evento

def serializar_recurso(recurso):
    """Convierte un recurso a diccionario para JSON"""
    return {
        'id': recurso.id,
        'nombre': recurso.nombre,
        'tipo': recurso.tipo,
        'cantidad': recurso.cantidad
        
    }

def deserializar_recurso(datos):
    """Convierte diccionario a objeto Recurso"""
    from models import Recurso
    return Recurso(
        datos['id'],
        datos['nombre'],
        datos['tipo'],
        datos['cantidad']
    )