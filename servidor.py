import queue
import socket
import threading
import time
import uuid
from dataclasses import dataclass
from datetime import datetime


HOST = "127.0.0.1"
PORT = 5000
WORKER_COUNT = 3
TASK_TIMEOUT_SECONDS = 20


@dataclass
class Task:
    task_id: str
    contenido: str
    client_ip: str
    response_queue: queue.Queue


class WorkerPool:
    def __init__(self, worker_count: int) -> None:
        self.worker_count = worker_count
        self.worker_queues = [queue.Queue() for _ in range(worker_count)]
        self.next_worker = 0
        self.lock = threading.Lock()
        self.running = True

    def start(self) -> None:
        for index in range(self.worker_count):
            worker_name = f"worker-{index + 1}"
            thread = threading.Thread(
                target=self._worker_loop,
                args=(index, worker_name),
                daemon=True,
                name=worker_name,
            )
            thread.start()
            print(f"{worker_name} iniciado y esperando tareas", flush=True)

    def submit(self, contenido: str, client_ip: str) -> str:
        response_queue = queue.Queue(maxsize=1)
        task = Task(
            task_id=str(uuid.uuid4())[:8],
            contenido=contenido,
            client_ip=client_ip,
            response_queue=response_queue,
        )

        with self.lock:
            worker_index = self.next_worker
            self.next_worker = (self.next_worker + 1) % self.worker_count

        self.worker_queues[worker_index].put(task)
        return response_queue.get(timeout=TASK_TIMEOUT_SECONDS)

    def stop(self) -> None:
        self.running = False
        for worker_queue in self.worker_queues:
            worker_queue.put(None)

    def _worker_loop(self, worker_index: int, worker_name: str) -> None:
        worker_queue = self.worker_queues[worker_index]

        while self.running:
            task = worker_queue.get()

            if task is None:
                break

            result = process_task(task, worker_name)
            task.response_queue.put(result)
            worker_queue.task_done()


def process_task(task: Task, worker_name: str) -> str:
    time.sleep(0.5)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    word_count = len(task.contenido.split())
    char_count = len(task.contenido)

    print(
        f"{worker_name} proceso tarea {task.task_id} "
        f"de {task.client_ip}: {task.contenido}",
        flush=True,
    )

    return (
        f"Tarea {task.task_id} procesada por {worker_name} | "
        f"palabras: {word_count} | caracteres: {char_count} | fecha: {timestamp}"
    )


def initialize_socket() -> socket.socket:
    # Configuracion del socket TCP/IP que recibe tareas desde los clientes.
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
    except OSError:
        server_socket.close()
        raise

    return server_socket


def handle_client(
    client_socket: socket.socket,
    client_address: tuple[str, int],
    workers: WorkerPool,
) -> None:
    client_ip = client_address[0]
    print(f"Cliente conectado desde {client_ip}:{client_address[1]}", flush=True)

    try:
        reader = client_socket.makefile("r", encoding="utf-8", newline="\n")
        writer = client_socket.makefile("w", encoding="utf-8", newline="\n")

        for line in reader:
            task_content = line.strip()

            if not task_content:
                continue

            try:
                result = workers.submit(task_content, client_ip)
            except queue.Empty:
                result = "Error: la tarea no fue procesada dentro del tiempo esperado."

            writer.write(result + "\n")
            writer.flush()
    except OSError as error:
        print(f"Error de socket con el cliente {client_ip}: {error}", flush=True)
    finally:
        client_socket.close()
        print(f"Cliente desconectado: {client_ip}", flush=True)


def accept_clients(server_socket: socket.socket, workers: WorkerPool) -> None:
    # Bucle principal: acepta clientes y distribuye sus tareas al pool de workers.
    while True:
        client_socket, client_address = server_socket.accept()
        client_thread = threading.Thread(
            target=handle_client,
            args=(client_socket, client_address, workers),
            daemon=True,
        )
        client_thread.start()


def main() -> None:
    workers = WorkerPool(WORKER_COUNT)
    workers.start()

    try:
        with initialize_socket() as server_socket:
            print(f"Servidor escuchando en {HOST}:{PORT}", flush=True)
            accept_clients(server_socket, workers)
    except KeyboardInterrupt:
        print("\nServidor finalizado por el usuario.", flush=True)
    except OSError as error:
        if getattr(error, "winerror", None) == 10048 or error.errno in {48, 98}:
            print(f"No se pudo iniciar el servidor: el puerto {PORT} esta ocupado.", flush=True)
        else:
            print(f"Error de socket en el servidor: {error}", flush=True)
    finally:
        workers.stop()


if __name__ == "__main__":
    main()
