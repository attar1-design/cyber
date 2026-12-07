import socket
import select


def close_client(client_socket):
    """
    close and remove the client
    :param client_socket: cliente socket
    :return: None
    """
    print(f"{open_clients[client_socket]} - disconnected")
    del open_clients[client_socket]
    client_socket.close()


#create server
server_soc = socket.socket()
server_soc.bind(("0.0.0.0", 1111))
server_soc.listen(3)

open_clients = {} #[socket] -> ip

current_num = 1000000000

while True:

    rlist, wlist,_ = select.select([server_soc]+list(open_clients.keys()),list(open_clients.keys()),[], 0.01)
    for current_socket in rlist:

        if current_socket is server_soc:
            client, addr = server_soc.accept()
            print(f"{addr[0]} - connected")
            open_clients[client] = addr[0]

        else:
            try:
                data = current_socket.recv(1024).decode()
            except Exception as e:
                print(str(e))
                data = ""

            if data == "":
                close_client(current_socket)


            else:
                print(data)
                msg = str(1000000*int(data))
                print(msg)

                if current_socket in wlist:
                    try:
                        current_socket.send(str(current_num).encode())
                        current_socket.send(msg.encode())

                    except Exception as e:
                        print(str(e))
                        close_client(current_socket)



        if current_num > 9999999999:
            print("Target not found")
            break

