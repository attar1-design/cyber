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

def compute_chunk(current_num, chunk, com_q):
    print("CPU count (multiprocessing):", multiprocessing.cpu_count())
    return_val = None
    for i in range(current_num, current_num+chunk):
        hash_num = hashlib.sha256(str(i).encode())
        print(hash_num)
        if hash_num.hexdigest().upper() == target_str:
            return_val = ("Target number found: ", i)
            break

    com_q.put(return_val)

my_soc = socket.socket()
cores = multiprocessing.cpu_count()
target_str = "EC9C0F7EDCC18A98B1F31853B1813301"
com_q = multiprocessing.Queue()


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

for i in range(0, cores):
    compute_proc = multiprocessing.Process(target=compute_chunk, args=(current_num, int(chunk/cores), com_q))
    compute_proc.start()
    current_num += chunk


while True:

    val = com_q.get()
    print(val)
    if val != None:
        print("Target number found: ", val)
        try:
            my_soc.send("Found".encode())
            my_soc.send(str(val).encode())

        except Exception as e:
            print(str(e))
            close_socket()

        break