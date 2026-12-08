import hashlib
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

def send_msg(msg, current_soc):
    """
    send an encrypted msg to the server
    :param msg: msg to send
    :return: none
    """
    msg = str(msg)
    msg_len = str(len(str(msg))).zfill(4)

    try:
        current_soc.send(msg_len.encode())
        current_soc.send(str(msg).encode())
    except Exception as e:
        print(str(e))
        close_client(current_soc)


#create server
server_soc = socket.socket()
server_soc.bind(("0.0.0.0", 1111))
server_soc.listen(3)

open_clients = {} #[socket] -> ip
active_chunks = {}


target_str = "EC9C0F7EDCC18A98B1F31853B1813301"
current_num = 1000000000
uncomputed_chunks = []

is_found = False
while not is_found:

    rlist, wlist,_ = select.select([server_soc]+list(open_clients.keys()),list(open_clients.keys()),[], 0.01)
    for current_socket in rlist:

        if current_socket is server_soc:
            client, addr = server_soc.accept()
            print(f"{addr[0]} - connected")
            open_clients[client] = addr[0]

        else:
            try:
                len = int(current_socket.recv(4).decode())
                data = current_socket.recv(len).decode()
            except Exception as e:
                print(str(e))
                data = ""

            if data == "":
                close_client(current_socket)


            elif data == "found":
                try:
                    len = int(current_socket.recv(4).decode())
                    data = current_socket.recv(len).decode()
                except Exception as e:
                    print(str(e))
                    data = ""

                hashed_result = hashlib.sha256(data.encode()).hexdigest().upper()

                if hashed_result == target_str:
                    print("the number found is: ", data)
                    is_found = True
                    break
                else:
                    uncomputed_chunks.append(active_chunks[current_socket])
                    close_client(current_socket)

            elif data == "Not Found":
                print(data, "sending new chunk")
                assigned_num = current_num
                try:
                    len = int(current_socket.recv(4).decode())
                    cores = current_socket.recv(len).decode()
                except Exception as e:
                    print(str(e))
                    cores = ""

                if uncomputed_chunks:
                    assigned_num, chunk = uncomputed_chunks.pop(0)
                else:
                    chunk = 1000000*int(cores)
                    current_num += chunk

                active_chunks[current_socket] = (assigned_num, chunk)

                if current_socket in wlist:
                    msg = f"{assigned_num}${chunk}"
                    send_msg(msg, current_socket)


            else:
                print(data, "cores")

                chunk = 1000000 * int(data)
                active_chunks[current_socket] = (current_num, chunk)

                if current_socket in wlist:
                    msg = f"{current_num}${chunk}"
                    send_msg(msg, current_socket)

                current_num += chunk

    if current_num > 9999999999:

        print("Target not found")
        break

