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

def compute_chunk(pending_q, result_q, target_str):
    while True:
        chunk = pending_q.get()
        if chunk is None:
            break

        start_num, end_num = chunk
        return_val = None
        for i in range(start_num, end_num):
            hash_num = hashlib.md5(str(i).encode())
            if hash_num.hexdigest().upper() == target_str:
                return_val = i
                break

        result_q.put(return_val)


def send_msg(msg):
    """
    send an encrypted msg to the server
    :param msg: msg to send
    :return: none
    """

    msg_len = str(len(str(msg))).zfill(4)

    try:
        my_soc.send(msg_len.encode())
        my_soc.send(str(msg).encode())
    except Exception as e:
        print(str(e))
        close_socket()


my_soc = socket.socket()
if __name__ == '__main__':

    cores = multiprocessing.cpu_count()
    result_q = multiprocessing.Queue()
    pending_q = multiprocessing.Queue()
    processes = []

    try:
        my_soc.connect(('127.0.0.1', 1111))
    except Exception as e:
        print(str(e))
        close_socket()

    try:
        len_data = int(my_soc.recv(4).decode())
        target_str = my_soc.recv(len_data).decode()
    except Exception as e:
        print(str(e))
        close_socket()

    send_msg("Request")
    send_msg(cores)

    try:
        len_data = int(my_soc.recv(4).decode())
        data = my_soc.recv(len_data).decode()
    except Exception as e:
        print(str(e))
        close_socket()

    current_num, chunk = data.split("$")
    current_num = int(current_num)
    chunk = int(chunk)


    total_slices = cores * 4
    slice_size = int(chunk / total_slices)

    print(f"Starting to compute: {current_num} - {current_num + chunk}")
    for i in range(total_slices):
        end_num = current_num + slice_size
        if i == total_slices - 1:
            end_num += int(chunk) % total_slices
        pending_q.put((current_num, end_num))
        current_num = end_num

    for i in range(0, cores):
        compute_proc = multiprocessing.Process(target=compute_chunk, args=(pending_q, result_q, target_str))
        processes.append(compute_proc)
        compute_proc.start()


    count = 0
    while True:

        if count < total_slices:
            val = result_q.get()

        if val != None:
            print("Target number found: ", val)
            send_msg("Found")
            send_msg(val)

            for i in range(cores):
                pending_q.put(None)
            for p in processes:
                p.join()

            break

        elif val is None and count < total_slices:
            count += 1


        else:
            print("finished computing chunk, requesting a new one from server")

            send_msg("Request")
            send_msg(cores)

            try:
                len_data = int(my_soc.recv(4).decode())
                data = my_soc.recv(len_data).decode()
            except Exception as e:
                print(str(e))
                close_socket()

            current_num, chunk = data.split("$")
            current_num = int(current_num)
            chunk = int(chunk)

            total_slices = cores * 4
            slice_size = int(chunk / total_slices)

            print(f"Starting to compute: {current_num} - {current_num + chunk}")
            for i in range(total_slices):
                end_num = current_num + slice_size
                if i == total_slices - 1:
                    end_num += int(chunk) % total_slices
                pending_q.put((current_num, end_num))
                current_num = end_num

            count = 0