from typing import List

class ReglaTorneoRequiereJueces:
    def validar(self, evento, recursos_solicitados: List):
        if evento.tipo == "torneo":
            # Buscar la mesa principal y contar cuántas unidades se solicitan
            mesas_solicitadas = 0
            for recurso in recursos_solicitados:
                if recurso.tipo == "mesa" and recurso.nombre == "Mesa Principal":
                    # Contar cuántas veces aparece la mesa 
                    mesas_solicitadas += 1
            
            # Verificar si hay suficientes jueces (1 juez por mesa solicitada)
            jueces_asignados = 0
            for recurso in recursos_solicitados:
                if recurso.tipo == "juez":
                    jueces_asignados += 1
            
            if mesas_solicitadas > 0 and jueces_asignados < mesas_solicitadas:
                return False, f"❌ Los torneos requieren 1 juez por mesa. Tienes {mesas_solicitadas} mesa(s) solicitada(s) pero solo {jueces_asignados} juez(es)"
        
        return True, "✅ Regla de jueces cumplida"
    
class ReglaTorneoBarajaUnica:
    def validar(self, evento, recursos_solicitados: List):
        if evento.tipo == "torneo":
            tipos_baraja = []
            for recurso in recursos_solicitados:
                if recurso.tipo == "baraja" and recurso.nombre.startswith("Decks"):
                    # Extraer el tipo de baraja del nombre
                    tipo = recurso.nombre.replace("Decks ", "")
                    if tipo not in tipos_baraja:
                        tipos_baraja.append(tipo)
            
            if len(tipos_baraja) > 1:
                return False, f"❌ Los torneos no pueden mezclar barajas. Tienes: {', '.join(tipos_baraja)}"
        
        return True, "✅ Regla de baraja única cumplida"    

class ReglaSalaLibreNoMezcla:
    def validar(self, evento, recursos_solicitados: List):
        if evento.tipo == "sala_libre":
            # Verificar si hay múltiples tipos de baraja
            tipos_baraja = []
            for recurso in recursos_solicitados:
                if recurso.tipo == "baraja" and recurso.nombre.startswith("Decks"):
                    tipo = recurso.nombre.replace("Decks ", "")
                    if tipo not in tipos_baraja:
                        tipos_baraja.append(tipo)
            
            if len(tipos_baraja) > 1:
                return False, f"❌ En sala libre no se pueden mezclar barajas en la misma sesión. Tienes: {', '.join(tipos_baraja)}"
         
            
        
        return True, "✅ Regla de sala libre cumplida"    
    
class GestorReglasColiseo:
    def __init__(self):
        self.reglas = [
            ReglaTorneoRequiereJueces(),
            ReglaTorneoBarajaUnica(), 
            ReglaSalaLibreNoMezcla()
        ]
    
    def validar_todas(self, evento, recursos_solicitados):
        for regla in self.reglas:
            valido, mensaje = regla.validar(evento, recursos_solicitados)
            if not valido:
                return False, mensaje
        return True, "✅ Todas las reglas del Coliseo cumplidas"