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

def compute_chunk(current_num, chunk):
    print("CPU count (multiprocessing):", multiprocessing.cpu_count())
    for i in range(current_num, chunk):
        hash_num = hashlib.sha256(i)
        print(hash_num)
        if hash_num == target_str:
            break


my_soc = socket.socket()
cores = multiprocessing.cpu_count()
target_str = "EC9C0F7EDCC18A98B1F31853B1813301"

try:
    my_soc.connect(('127.0.0.1', 1111))
except Exception as e:
    print(str(e))
    close_socket()



while True:

    try:
        my_soc.send(str(cores).encode())

    except Exception as e:
        print(str(e))
        close_socket()


    try:
        current_num = my_soc.recv(1024).decode()
        chunk = my_soc.recv(1024).decode()
    except Exception as e:
        print(str(e))
        close_socket()
        break

    print(current_num, current_num)

    for i in range(0, cores):
        compute_proc = multiprocessing.Process(target=compute_chunk, args=(current_num, (int(chunk)/cores),))