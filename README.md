# PFO 3 - Rediseno como Sistema Distribuido

Entrega local en Python para la PFO 3. El proyecto toma la idea de tareas de la PFO 2 y la rediseña como una arquitectura cliente-servidor con sockets y workers.

## Entregables

- Diagrama del sistema distribuido en `docs/diagrama.md`.
- Codigo Python con servidor y cliente por sockets.
- Workers locales dentro del servidor usando hilos.

## Aclaracion de alcance

El diagrama cumple la arquitectura pedida por la consigna: clientes moviles/web, balanceador Nginx/HAProxy, servidores workers con pool de hilos, RabbitMQ y almacenamiento distribuido PostgreSQL/S3.

La implementacion en Python es una version local funcional: un cliente envia tareas por socket, el servidor las recibe y las distribuye a workers locales con hilos. No requiere deploy ni infraestructura externa.

## Requisitos

- Python 3.10 o superior
- No requiere dependencias externas

## Ejecucion

Abrir una terminal en la carpeta del proyecto:

```powershell
cd C:\Users\USURIO\Desktop\PFO3GONZALO
```

Levantar el servidor:

```powershell
python servidor.py
```

En otra terminal, ejecutar el cliente:

```powershell
cd C:\Users\USURIO\Desktop\PFO3GONZALO
python cliente.py
```

Escribir tareas desde el cliente. Para finalizar:

```text
salir
```

## Prueba manual sugerida

1. Levantar `servidor.py` y verificar que inicie `worker-1`, `worker-2` y `worker-3`.
2. Ejecutar `cliente.py`.
3. Enviar varias tareas, por ejemplo:

```text
calcular metricas del reporte
procesar archivo de usuarios
validar pedido numero 123
```

4. Confirmar que el cliente recibe resultados con el worker que proceso cada tarea.
5. Confirmar en la terminal del servidor que las tareas fueron distribuidas entre workers.
6. Iniciar una segunda vez `servidor.py` para verificar el error de puerto ocupado.

## Capturas recomendadas

Guardar las imagenes en la carpeta `pruebas/`:

- `01_diagrama.png`
- `02_servidor_workers.png`
- `03_cliente_tareas.png`
- `04_distribucion_workers.png`
- `05_error_puerto_ocupado.png`

## Relacion con la PFO 2

La PFO 2 implementaba tareas con Flask, SQLite y sesiones. Esta PFO 3 rediseña el sistema como cliente-servidor distribuido: el cliente ya no usa HTTP/Flask, sino sockets TCP, y el servidor distribuye el procesamiento a workers.
