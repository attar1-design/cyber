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



if __name__ == '__main__':
    my_soc = socket.socket()
    cores = multiprocessing.cpu_count()
    target_str = "EC9C0F7EDCC18A98B1F31853B1813301"
    com_q = multiprocessing.Queue()
    processes = []

    try:
        my_soc.connect(('127.0.0.1', 1111))
    except Exception as e:
        print(str(e))
        close_socket()





    try:
        my_soc.send(str(cores).encode())

    except Exception as e:
        print(str(e))
        close_socket()



    try:
        current_num = int(my_soc.recv(1024).decode())
        chunk = int(my_soc.recv(1024).decode())
    except Exception as e:
        print(str(e))
        close_socket()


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
            try:
                my_soc.send("Found".encode())
                my_soc.send(str(val).encode())

            except Exception as e:
                print(str(e))
                close_socket()
            break

        elif val is None and count < cores:
            count += 1
            print(count)

        else:
            print(count)

            for p in processes:
                p.terminate()
                p.join()


            try:
                current_num = int(my_soc.recv(1024).decode())
                chunk = int(my_soc.recv(1024).decode())
            except Exception as e:
                print(str(e))
                close_socket()


            chunk_per_core = int(chunk / cores)
            end_num = current_num + chunk_per_core

            processes = []
            for i in range(0, cores):
                compute_proc = multiprocessing.Process(target=compute_chunk, args=(current_num, end_num, com_q, target_str))
                compute_proc.start()
                processes.append(compute_proc)

                current_num += chunk_per_core
                end_num = current_num + chunk_per_core

            count = 0