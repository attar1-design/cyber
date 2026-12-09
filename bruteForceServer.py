import hashlib
import socket
import time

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
count_chunks = 0
num_computers = 0
start_time = time.perf_counter()

is_finished = False
while not is_finished:

    rlist, wlist,_ = select.select([server_soc]+list(open_clients.keys()),list(open_clients.keys()),[], 0.01)
    for current_socket in rlist:

        if current_socket is server_soc:
            client, addr = server_soc.accept()
            print(f"{addr[0]} - connected")
            open_clients[client] = addr[0]
            send_msg(target_str, client)
            num_computers += 1

        else:
            try:
                len_data = int(current_socket.recv(4).decode())
                data = current_socket.recv(len_data).decode()
            except Exception as e:
                print(str(e))
                data = ""

            if data == "":
                close_client(current_socket)


            elif data == "Found":
                try:
                    len_data = int(current_socket.recv(4).decode())
                    data = current_socket.recv(len_data).decode()
                except Exception as e:
                    print(str(e))
                    data = ""

                hashed_result = hashlib.md5(str(data).encode()).hexdigest().upper()

                if hashed_result == target_str:
                    print("Number found! The number is: ",data)
                    print("found by: ", open_clients[current_socket])
                    print("number of computers worked: ", num_computers)
                    total_time = time.perf_counter() - start_time
                    minutes, seconds = divmod(total_time, 60)
                    print(f"Total time took: {int(minutes)} minutes and {seconds:.2f} seconds")

                    is_finished = True
                    break

                else:
                    uncomputed_chunks.append(active_chunks[current_socket])
                    close_client(current_socket)

            elif data == "Request":
                count_chunks += 1
                print(f"sending new chunk to: {open_clients[current_socket]}, chunk number: {count_chunks}\ncurrent number: {current_num}")

                assigned_num = current_num
                try:
                    len_data = int(current_socket.recv(4).decode())
                    cores = current_socket.recv(len_data).decode()
                except Exception as e:
                    print(str(e))
                    cores = ""

                if uncomputed_chunks:
                    assigned_num, chunk = uncomputed_chunks.pop(0)
                    count_chunks -= 1
                else:
                    chunk = 15000000 * int(cores)
                    current_num += chunk

                active_chunks[current_socket] = (assigned_num, chunk)

                if current_socket in wlist:
                    msg = f"{assigned_num}${chunk}"
                    send_msg(msg, current_socket)


            # else:
            #     print(data, "cores")
            #     print("sending first chunk")
            #     count_chunks += 1
            #
            #
            #     chunk = 15000000 * int(data)
            #     active_chunks[current_socket] = (current_num, chunk)
            #
            #     if current_socket in wlist:
            #         msg = f"{current_num}${chunk}"
            #         send_msg(msg, current_socket)
            #
            #     current_num += chunk

    if current_num > 9999999999:
        print("Target not found")
        is_finished = True
        break

