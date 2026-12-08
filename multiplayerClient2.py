import hashlib
import multiprocessing
import socket


def close_socket():
    '''
    print massage and close the socket
    :return: none
    '''
    my_soc.close()
    exit("the server is down, try again later")

def compute_chunk(current_num, end_num, com_q, target_str):
    #print("CPU count (multiprocessing):", multiprocessing.cpu_count())
    return_val = None
    for i in range(current_num, end_num):
        hash_num = hashlib.sha256(str(i).encode())
        if hash_num.hexdigest().upper() == target_str:
            return_val = i
            break

    com_q.put(return_val)


def send_msg(msg):
    """
    send an encrypted msg to the server
    :param msg: msg to send
    :return: none
    """
    msg_len = str(len(msg)).zfill(4)

    try:
        my_soc.send(msg_len.encode())
        my_soc.send(str(msg).encode())
    except Exception as e:
        print(str(e))
        close_socket()


my_soc = socket.socket()
if __name__ == '__main__':

    cores = multiprocessing.cpu_count()
    target_str = "EC9C0F7EDCC18A98B1F31853B1813301"
    com_q = multiprocessing.Queue()
    processes = []

    try:
        my_soc.connect(('127.0.0.1', 1111))
    except Exception as e:
        print(str(e))
        close_socket()

    send_msg(cores)

    try:
        len = int(my_soc.recv(4).decode())
        data = my_soc.recv(len).decode()
    except Exception as e:
        print(str(e))
        close_socket()
    current_num, chunk = data.split("$")


    print(current_num, chunk)
    chunk_per_core = int(chunk / cores)
    end_num = current_num + chunk_per_core

    for i in range(0, cores):
        compute_proc = multiprocessing.Process(target=compute_chunk, args=(current_num, end_num, com_q, target_str))
        processes.append(compute_proc)
        compute_proc.start()

        current_num += chunk_per_core
        end_num = current_num + chunk_per_core

    count = 0
    while True:

        val = com_q.get()
        #print(val)
        if val != None:
            print("Target number found: ", val)
            send_msg("Found")
            send_msg(val)


        elif val is None and count < cores:
            count += 1
            print(count)


        #elif val is None and count > cores:
        else:
            print(count, "finished computing chunk")
            for p in processes:
                p.join()

            send_msg("Not_Found")
            send_msg(cores)

            try:
                len = int(my_soc.recv(4).decode())
                data = my_soc.recv(len).decode()
            except Exception as e:
                print(str(e))
                close_socket()
            current_num, chunk = data.split("$")
            current_num = int(current_num)


            chunk_per_core = int(int(chunk) / cores)
            end_num = current_num + chunk_per_core

            processes = []
            for i in range(0, cores):
                compute_proc = multiprocessing.Process(target=compute_chunk, args=(current_num, end_num, com_q, target_str))
                compute_proc.start()
                processes.append(compute_proc)

                current_num += chunk_per_core
                end_num = current_num + chunk_per_core

            count = 0