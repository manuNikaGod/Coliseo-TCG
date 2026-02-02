El proyecto consiste en una herramienta de gestión para el local "Coliseo TCG",
un espacio dedicado a los juegos de cartas coleccionables. El sistema permite la planificación de dos tipos principales de actividades:
Torneos y Sala Libre.

El dominio maneja recursos limitados que incluyen mesas principales, jueces y una variedad de barajas (Decks)
de franquicias como Yu-GiOh!, Magic: The Gathering, One Piece y Pokémon. 
La aplicación automatiza la validación de reglas de negocio complejas, asegurando que cada evento cuente con el personal necesario y
que no existan conflictos de inventario o de tiempo entre las actividades programadas.

Se optó por una arquitectura modular para separar la interfaz de usuario de la lógica de negocio. 
Esta estructura se divide en los siguientes componentes:

Modelado (models.py): Se definieron las entidades base como Recurso y Evento, permitiendo que cada recurso mantenga un 
registro de sus propias asignaciones.

Restricciones (constraints.py): Se implementó un gestor de reglas independiente. Esto permite que las políticas 
del local (como la necesidad de jueces en torneos) sean verificadas de forma centralizada antes de confirmar cualquier reserva.

Utilidades (utils.py): Aquí reside la lógica matemática para la detección de solapamiento de horarios y la gestión de la 
persistencia de datos en formato JSON.

Antes de iniciar a programar, se identificó que el problema principal no era la creación de eventos, 
sino la disponibilidad dinámica de recursos. Se decidió utilizar un sistema de "conteo de unidades en tiempo real" en lugar de un 
calendario estático.
Se escogió esta idea porque permite una flexibilidad total: el sistema no solo sabe que una mesa está ocupada, sino cuántas 
de las cuatro unidades totales están libres en un minuto específico del día. Asimismo, se prefirió el uso de JSON para 
la persistencia por ser un estándar ligero que facilita la lectura y edición manual de los datos sin necesidad de una
base de datos compleja.


Durante el desarrollo, se presentó un desafío significativo en la lógica de solapamiento de horarios. Inicialmente, 
se consideraron casos simples, pero se debieron contemplar intervalos semi-abiertos para permitir que un evento inicie exactamente 
al terminar otro sin generar errores falsos.
Otro problema enfrentado fue la gestión de dependencias entre recursos. Se tuvo que refinar el código para que, si un torneo requiere 
una mesa, el sistema verifique automáticamente si también existe un juez disponible, vinculando la disponibilidad de dos 
recursos distintos bajo una misma regla de negocio.
