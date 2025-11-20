from models import Recurso, Evento
from datetime import datetime, timedelta
from utils import verificar_disponibilidad_recursos, serializar_recurso, serializar_evento, deserializar_recurso, deserializar_evento
from constraints import GestorReglasColiseo
import json

def inicializar_recursos():
    """Crea todos los recursos del coliseo tcg CORREGIDO"""
    recursos = []
    
    # CORREGIDO: Una sola mesa principal con 4 unidades
    recursos.append(Recurso("mesa_principal", "Mesa Principal", "mesa", 4))
        
    # 2. Barajas (decks de cada juego)
    recursos.append(Recurso("yugioh", "Decks YuGiOh", "baraja", 10))
    recursos.append(Recurso("magic", "Decks Magic", "baraja", 8))
    recursos.append(Recurso("one_piece", "Decks One Piece", "baraja", 6))
    recursos.append(Recurso("pokemon", "Decks Pokemon", "baraja", 12))
    
    # 3. Tapetes
    recursos.append(Recurso("tapetes", "Tapetes de juego", "tapete", 8))

    # 4. Jueces
    recursos.append(Recurso("jueces", "Jueces disponibles", "juez", 3))
    
    return recursos

def mostrar_recursos(recursos):
    """Muestra todos los recursos disponibles CORREGIDO"""
    print("\n=== RECURSOS DEL COLISEO TCG ===")
    for recurso in recursos:
        print(f"- {recurso}")

def listar_eventos(eventos):
    """Muestra todos los eventos programados"""
    print("\n=== EVENTOS PROGRAMADOS ===")
    if not eventos:
        print("No hay eventos programados")
        return
    
    for i, evento in enumerate(eventos, 1):
        print(f"{i}. {evento}")

def mostrar_estado_recursos(recursos, eventos):
    """Muestra el estado REAL de los recursos CORREGIDO"""
    print("\n=== ESTADO REAL DE RECURSOS ===")
    
    ahora = datetime.now()
    for recurso in recursos:
        # Calcular unidades realmente ocupadas
        unidades_ocupadas = 0
        for evento in recurso.eventos_asignados:
            if evento.fin > ahora:  # Solo eventos futuros o en curso
                unidades_ocupadas += 1
        
        disponibles = max(0, recurso.cantidad - unidades_ocupadas)
        estado = "DISPONIBLE" if disponibles > 0 else "AGOTADO"
        
        print(f"\n• {recurso.nombre}")
        print(f"  Unidades: {disponibles}/{recurso.cantidad} libres")
        print(f"  Ocupadas: {unidades_ocupadas}/{recurso.cantidad}")
        print(f"  Estado: {estado}")

def planificar_evento_con_reglas(recursos, eventos):
    """Función mejorada con validaciones de conflicto Y reglas del Coliseo"""
    print("\n=== PLANIFICAR NUEVO EVENTO ===")
    
    # 1. Pedir datos básicos
    nombre = input("Nombre del evento: ")
    
    while True:
        tipo = input("Tipo (torneo/sala_libre): ").lower()
        if tipo in ["torneo", "sala_libre"]:
            break
        print("❌ Tipo debe ser 'torneo' o 'sala_libre'")
    
    try:
        fecha_str = input("Fecha inicio (YYYY-MM-DD HH:MM): ")
        inicio = datetime.strptime(fecha_str, "%Y-%m-%d %H:%M")
        
        duracion = int(input("Duración en horas: "))
        fin = inicio + timedelta(hours=duracion)
        
    except ValueError:
        print("❌ Formato de fecha incorrecto. Usa: 2024-01-15 14:00")
        return
    
    # Validar que la fecha no sea en el pasado
    if inicio < datetime.now():
        print("❌ No puedes planificar eventos en el pasado")
        return

    # Validar que la duración sea positiva
    if duracion <= 0:
        print("❌ La duración debe ser mayor a 0 horas")
        return

    # Validar horario de funcionamiento (9:00 - 17:00)
    if inicio.hour < 9 or fin.hour > 17:
        print("❌ El Coliseo solo funciona de 9:00 a 17:00")
        return
    
    # 2. Recursos necesarios
    print("\nRecursos disponibles:")
    mostrar_recursos(recursos)
    
    recursos_seleccionados = []
    while True:
        recurso_nombre = input("\nIngresa nombre de recurso (o 'fin' para terminar): ")
        if recurso_nombre.lower() == 'fin':
            break
        
        recurso_encontrado = None
        for recurso in recursos:
            if recurso.nombre.lower() == recurso_nombre.lower():
                recurso_encontrado = recurso
                break
        
        if recurso_encontrado:
            # VERIFICAR DISPONIBILIDAD INDIVIDUAL
            if not recurso_encontrado.esta_disponible(inicio, fin):
                print(f"❌ {recurso_encontrado.nombre} no está disponible en ese horario")
                continue
                
            # Preguntar cantidad si el recurso tiene más de 1 unidad
            cantidad = 1
            if recurso_encontrado.cantidad > 1:
                try:
                    cantidad = int(input(f"Cantidad de '{recurso_encontrado.nombre}' (max {recurso_encontrado.cantidad}): "))
                    if cantidad < 1 or cantidad > recurso_encontrado.cantidad:
                        print(f"❌ Cantidad debe estar entre 1 y {recurso_encontrado.cantidad}")
                        continue
                except ValueError:
                    print("❌ Cantidad debe ser un número")
                    continue
            
            # Agregar el recurso la cantidad de veces solicitada
            for _ in range(cantidad):
                recursos_seleccionados.append(recurso_encontrado)
                
            print(f"✅ Recurso agregado: {recurso_encontrado.nombre} x{cantidad}")
        else:
            print("❌ Recurso no encontrado")
    
    if not recursos_seleccionados:
        print("❌ Debes seleccionar al menos un recurso")
        return
    
    # 3. VERIFICAR DISPONIBILIDAD CONJUNTA (conflictos de horario)
    print("\n🔍 Verificando disponibilidad de todos los recursos...")
    disponible, mensaje = verificar_disponibilidad_recursos(recursos_seleccionados, inicio, fin)
    
    if not disponible:
        print(f"❌ No se puede planificar el evento: {mensaje}")
        return
    
    # 4. CREAR EVENTO TEMPORAL PARA VALIDAR REGLAS
    evento_id = f"evento_{len(eventos) + 1:03d}"
    nuevo_evento_temporal = Evento(evento_id, nombre, tipo, inicio, fin)
    nuevo_evento_temporal.recursos = recursos_seleccionados
    
    # 5. VALIDAR REGLAS DEL COLISEO TCG
    print("\n📋 Verificando reglas del Coliseo TCG...")
    gestor_reglas = GestorReglasColiseo()
    valido, mensaje_reglas = gestor_reglas.validar_todas(nuevo_evento_temporal, recursos_seleccionados)
    
    if not valido:
        print(f"❌ Violación de reglas del Coliseo: {mensaje_reglas}")
        return
    
    print("✅ Todas las reglas del Coliseo validadas")
    
    # 6. CREAR EL EVENTO DEFINITIVO Y ASIGNAR RECURSOS
    nuevo_evento = Evento(evento_id, nombre, tipo, inicio, fin)
    nuevo_evento.recursos = recursos_seleccionados
    
    # Asignar el evento a cada recurso
    for recurso in recursos_seleccionados:
        recurso.agregar_evento(nuevo_evento)
    
    eventos.append(nuevo_evento)
    
    print(f"\n🎉 EVENTO CREADO EXITOSAMENTE!")
    print(f"ID: {evento_id}")
    print(f"Nombre: {nombre}")
    print(f"Tipo: {tipo}")
    print(f"Horario: {inicio.strftime('%Y-%m-%d %H:%M')} a {fin.strftime('%H:%M')}")
    print(f"Recursos asignados: {len(recursos_seleccionados)} unidades")
    print(f"Reglas validadas: ✅ Jueces en torneos | ✅ Baraja única | ✅ No mezclar en sala libre")

def eliminar_evento(eventos):
    """Elimina un evento existente y libera sus recursos"""
    print("\n=== ELIMINAR EVENTO ===")
    
    if not eventos:
        print("No hay eventos para eliminar")
        return
    
    listar_eventos(eventos)
    
    try:
        numero = int(input("\nNúmero del evento a eliminar: ")) - 1
        if 0 <= numero < len(eventos):
            evento_eliminado = eventos.pop(numero)
            
            # LIBERAR RECURSOS
            for recurso in evento_eliminado.recursos:
                recurso.remover_evento(evento_eliminado)
            
            print(f"✅ Evento eliminado: {evento_eliminado.nombre}")
            print(f"📋 Recursos liberados: {len(evento_eliminado.recursos)} unidades")
        else:
            print("❌ Número de evento inválido")
    except ValueError:
        print("❌ Ingresa un número válido")

def ver_agenda_recursos(recursos, eventos):
    """Muestra la agenda de cada recurso"""
    print("\n=== AGENDA DE RECURSOS ===")
    
    for recurso in recursos:
        print(f"\n📋 {recurso.nombre}:")
        eventos_futuros = [e for e in recurso.eventos_asignados if e.fin > datetime.now()]
        if not eventos_futuros:
            print("   Sin eventos asignados")
        else:
            for evento in eventos_futuros:
                print(f"   ⏰ {evento.inicio.strftime('%H:%M')}-{evento.fin.strftime('%H:%M')}: {evento.nombre}")

def buscar_hueco_disponible(recursos, eventos):
    """Encuentra el próximo horario disponible para recursos específicos - MEJORADO"""
    print("\n=== BUSCAR HUECO DISPONIBLE ===")
    
    # 1. Mostrar recursos disponibles
    print("Recursos disponibles:")
    mostrar_recursos(recursos)
    
    # 2. Seleccionar recursos a buscar
    recursos_a_buscar = []
    while True:
        recurso_nombre = input("\nIngresa nombre de recurso a buscar (o 'fin' para terminar): ")
        if recurso_nombre.lower() == 'fin':
            break
        
        recurso_encontrado = None
        for recurso in recursos:
            if recurso.nombre.lower() == recurso_nombre.lower():
                recurso_encontrado = recurso
                break
        
        if recurso_encontrado:
            if recurso_encontrado not in recursos_a_buscar:
                # Preguntar cantidad deseada
                cantidad = 1
                if recurso_encontrado.cantidad > 1:
                    try:
                        cantidad = int(input(f"Cantidad deseada de '{recurso_encontrado.nombre}' (max {recurso_encontrado.cantidad}): "))
                        if cantidad < 1 or cantidad > recurso_encontrado.cantidad:
                            print(f"❌ Cantidad debe estar entre 1 y {recurso_encontrado.cantidad}")
                            continue
                    except ValueError:
                        print("❌ Cantidad debe ser un número")
                        continue
                
                # Agregar el recurso la cantidad de veces
                for _ in range(cantidad):
                    recursos_a_buscar.append(recurso_encontrado)
                    
                print(f"✅ Recurso agregado a la búsqueda: {recurso_encontrado.nombre} x{cantidad}")
            else:
                print(f"⚠️  El recurso {recurso_encontrado.nombre} ya está en la búsqueda")
        else:
            print("❌ Recurso no encontrado")
    
    if not recursos_a_buscar:
        print("❌ Debes seleccionar al menos un recurso")
        return
    
    # 3. Pedir duración deseada
    try:
        duracion = int(input("\nDuración deseada en horas: "))
        if duracion <= 0:
            print("❌ La duración debe ser mayor a 0")
            return
    except ValueError:
        print("❌ La duración debe ser un número entero")
        return
    
    # 4. Buscar hueco empezando desde mañana a las 10:00 AM
    hoy = datetime.now()
    hora_inicio_busqueda = hoy.replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
    
    print(f"\n🔍 Buscando hueco para {duracion} hora(s) con {len(recursos_a_buscar)} unidades de recursos...")
    print("⏳ Esto puede tomar unos segundos...")
    
    # Buscar en los próximos 7 días
    hueco_encontrado = None
    for dia in range(7):
        fecha_actual = hora_inicio_busqueda + timedelta(days=dia)
        
        # Buscar en horario de 10:00 a 17:00
        for hora in range(10, 18):
            if hora + duracion > 17:
                continue
                
            inicio_prueba = fecha_actual.replace(hour=hora, minute=0, second=0, microsecond=0)
            fin_prueba = inicio_prueba + timedelta(hours=duracion)
            
            # Verificar disponibilidad de TODOS los recursos
            disponible, mensaje = verificar_disponibilidad_recursos(recursos_a_buscar, inicio_prueba, fin_prueba)
            
            if disponible:
                hueco_encontrado = (inicio_prueba, fin_prueba)
                break
        
        if hueco_encontrado:
            break
    
    if hueco_encontrado:
        inicio, fin = hueco_encontrado
        print(f"\n🎉 ¡HUECO ENCONTRADO!")
        print(f"📅 Fecha: {inicio.strftime('%A %d de %B %Y')}")
        print(f"⏰ Horario: {inicio.strftime('%H:%M')} a {fin.strftime('%H:%M')}")
        print(f"🕒 Duración: {duracion} hora(s)")
        
        # Mostrar recursos disponibles
        recursos_agrupados = {}
        for recurso in recursos_a_buscar:
            if recurso.nombre not in recursos_agrupados:
                recursos_agrupados[recurso.nombre] = 0
            recursos_agrupados[recurso.nombre] += 1
        
        print(f"📋 Recursos disponibles:")
        for nombre, cantidad in recursos_agrupados.items():
            print(f"   • {nombre}: {cantidad} unidad(es)")
        
        # Preguntar si quiere planificar automáticamente
        planificar_ahora = input("\n¿Quieres planificar un evento en este hueco? (s/n): ").lower()
        if planificar_ahora == 's':
            planificar_en_hueco(recursos, eventos, recursos_a_buscar, inicio, duracion)
    else:
        print(f"\n❌ No se encontró hueco disponible en los próximos 7 días")
        print("💡 Sugerencia: Intenta con menos recursos o una duración más corta")

def planificar_en_hueco(recursos, eventos, recursos_seleccionados, inicio, duracion):
    """Planifica un evento automáticamente en un hueco encontrado"""
    print("\n=== PLANIFICACIÓN AUTOMÁTICA ===")
    
    nombre = input("Nombre del evento: ")
    
    while True:
        tipo = input("Tipo (torneo/sala_libre): ").lower()
        if tipo in ["torneo", "sala_libre"]:
            break
        print("❌ Tipo debe ser 'torneo' o 'sala_libre'")
    
    fin = inicio + timedelta(hours=duracion)
    
    # Validar reglas del Coliseo
    evento_id = f"evento_{len(eventos) + 1:03d}"
    nuevo_evento_temporal = Evento(evento_id, nombre, tipo, inicio, fin)
    nuevo_evento_temporal.recursos = recursos_seleccionados
    
    gestor_reglas = GestorReglasColiseo()
    valido, mensaje_reglas = gestor_reglas.validar_todas(nuevo_evento_temporal, recursos_seleccionados)
    
    if not valido:
        print(f"❌ No se puede planificar: {mensaje_reglas}")
        return
    
    # Crear el evento definitivo
    nuevo_evento = Evento(evento_id, nombre, tipo, inicio, fin)
    nuevo_evento.recursos = recursos_seleccionados
    
    # Asignar el evento a cada recurso
    for recurso in recursos_seleccionados:
        recurso.agregar_evento(nuevo_evento)
    
    eventos.append(nuevo_evento)
    
    print(f"\n🎉 EVENTO CREADO EXITOSAMENTE EN EL HUECO ENCONTRADO!")
    print(f"📅 {inicio.strftime('%A %d de %B %Y')}")
    print(f"⏰ {inicio.strftime('%H:%M')} a {fin.strftime('%H:%M')}")
    print(f"📋 Recursos: {len(recursos_seleccionados)} unidades")

def guardar_datos(recursos, eventos, archivo="datos_coliseo.json"):
    """Guarda todos los datos del sistema en un archivo JSON"""
    try:
        datos = {
            'recursos': [serializar_recurso(recurso) for recurso in recursos],
            'eventos': [serializar_evento(evento) for evento in eventos]
        }
        
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Datos guardados en {archivo}")
        print(f"   - {len(recursos)} recursos")
        print(f"   - {len(eventos)} eventos")
        
    except Exception as e:
        print(f"❌ Error al guardar datos: {e}")

def cargar_datos(archivo="datos_coliseo.json"):
    """Carga todos los datos del sistema desde un archivo JSON CORREGIDO"""
    try:
        with open(archivo, 'r', encoding='utf-8') as f:
            datos = json.load(f)
        
        # Reconstruir recursos
        recursos = [deserializar_recurso(dato) for dato in datos['recursos']]
        
        # Reconstruir eventos (necesitan referencias a recursos)
        eventos = []
        for dato_evento in datos['eventos']:
            evento = deserializar_evento(dato_evento, recursos)
            eventos.append(evento)
            
            # ✅ CORRECCIÓN: Reasignar eventos a recursos después de crear todos
            for recurso_id in dato_evento['recursos_ids']:
                for recurso in recursos:
                    if recurso.id == recurso_id:
                        if evento not in recurso.eventos_asignados:
                            recurso.agregar_evento(evento)
                        break
        
        print(f"✅ Datos cargados desde {archivo}")
        print(f"   - {len(recursos)} recursos")
        print(f"   - {len(eventos)} eventos")
        
        return recursos, eventos
        
    except FileNotFoundError:
        print("ℹ️ No se encontró archivo de datos, usando datos por defecto")
        return inicializar_recursos(), []
    except Exception as e:
        print(f"❌ Error al cargar datos: {e}")
        return inicializar_recursos(), []
    
    
def mostrar_menu():
    print("\n=== MENÚ PRINCIPAL ===")
    print("1. Listar recursos disponibles")
    print("2. Estado real de recursos")
    print("3. Listar eventos programados")
    print("4. Planificar nuevo evento")
    print("5. Ver agenda de recursos")
    print("6. Eliminar evento")
    print("7. Buscar hueco disponible")
    print("8. Guardar datos")
    print("9. Salir")
    return input("Selecciona una opción (1-9): ")

def main():
    # Cargar datos al inicio
    recursos, eventos = cargar_datos()
    
    print("🎮 BIENVENIDO AL COLISEO TCG 🎮")
    print("Sistema cargado correctamente!")
    
    while True:
        opcion = mostrar_menu()
        
        if opcion == "1":
            mostrar_recursos(recursos)
        elif opcion == "2":
            mostrar_estado_recursos(recursos, eventos)
        elif opcion == "3":
            listar_eventos(eventos)
        elif opcion == "4":
            planificar_evento_con_reglas(recursos, eventos)
        elif opcion == "5":
            ver_agenda_recursos(recursos, eventos)
        elif opcion == "6":
            eliminar_evento(eventos)
        elif opcion == "7":
            buscar_hueco_disponible(recursos, eventos) 
        elif opcion == "8":
            guardar_datos(recursos, eventos)
        elif opcion == "9":
            # Guardar automáticamente al salir
            guardar_datos(recursos, eventos)
            print("¡Hasta pronto! 🎮")
            break
        else:
            print("❌ Opción no válida")

if __name__ == "__main__":
    main()