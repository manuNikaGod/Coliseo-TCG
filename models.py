from datetime import datetime

class Recurso:
    def __init__(self, id, nombre, tipo, cantidad=1):
        self.id = id
        self.nombre = nombre
        self.tipo = tipo
        self.cantidad = cantidad
        self.eventos_asignados = []
    
    def agregar_evento(self, evento):
        """Agrega un evento a la lista de eventos asignados"""
        if evento not in self.eventos_asignados:
            self.eventos_asignados.append(evento)
    
    def remover_evento(self, evento):
        """Remueve un evento de la lista de eventos asignados"""
        if evento in self.eventos_asignados:
            self.eventos_asignados.remove(evento)
    
    def esta_disponible(self, inicio, fin, evento_actual=None):
        """Verifica si el recurso está disponible en un horario"""
        from utils import verificar_disponibilidad_recurso
        disponible, _ = verificar_disponibilidad_recurso(self, inicio, fin, evento_actual)
        return disponible
    
    def __str__(self):
        return f"{self.nombre} (x{self.cantidad})"

class Evento:
    def __init__(self, id, nombre, tipo, inicio, fin):
        self.id = id
        self.nombre = nombre
        self.tipo = tipo
        self.inicio = inicio
        self.fin = fin
        self.recursos = []
        
    def __str__(self):
        recursos_str = ", ".join([r.nombre for r in self.recursos]) if self.recursos else "Sin recursos"
        return f"{self.nombre} [{self.tipo}] - {self.inicio.strftime('%Y-%m-%d %H:%M')} a {self.fin.strftime('%H:%M')} | Recursos: {recursos_str}"
    
    def to_dict(self):
        """Convierte evento a diccionario para guardar"""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'tipo': self.tipo,
            'inicio': self.inicio.isoformat(),
            'fin': self.fin.isoformat(),
            'recursos_ids': [recurso.id for recurso in self.recursos]
        }
    
    @classmethod
    def from_dict(cls, data, recursos):
        """Crea evento desde diccionario"""
        evento = cls(
            data['id'],
            data['nombre'],
            data['tipo'],
            datetime.fromisoformat(data['inicio']),
            datetime.fromisoformat(data['fin'])
        )
        
        # Reconstruir recursos
        for recurso_id in data['recursos_ids']:
            for recurso in recursos:
                if recurso.id == recurso_id:
                    evento.recursos.append(recurso)
                    recurso.agregar_evento(evento)
                    break
        
        return evento