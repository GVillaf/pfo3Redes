import socket


HOST = "127.0.0.1"
PORT = 5000


def main() -> None:
    try:
        with socket.create_connection((HOST, PORT)) as client_socket:
            reader = client_socket.makefile("r", encoding="utf-8", newline="\n")
            writer = client_socket.makefile("w", encoding="utf-8", newline="\n")

            print(f"Conectado al servidor en {HOST}:{PORT}")
            print("Escribi una tarea y presiona Enter. Para finalizar, escribi salir.")

            while True:
                task = input("Tarea: ")

                if task.strip().lower() == "salir":
                    print("Cliente finalizado.")
                    break

                if not task.strip():
                    print("La tarea no puede estar vacia.")
                    continue

                writer.write(task + "\n")
                writer.flush()

                response = reader.readline()
                if not response:
                    print("El servidor cerro la conexion.")
                    break

                print(response.strip())
    except ConnectionRefusedError:
        print("No fue posible conectarse. Verifica que el servidor este en ejecucion.")
    except OSError as error:
        print(f"Error de socket en el cliente: {error}")


if __name__ == "__main__":
    main()
