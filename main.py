from multiprocessing import Process, Lock
from multiprocessing import shared_memory
import numpy as np

def worker(shm_name, shape, dtype, index, lock):
    #импорт внутри функции, так как дочерний процесс не увидит импортированную библиотеку в главном процессе
    from multiprocessing import shared_memory
    import numpy as np

    #подключение к общей памяти
    shm = shared_memory.SharedMemory(name=shm_name)

    #создание массива
    arr = np.ndarray(shape=shape, dtype=dtype, buffer=shm.buf)

    #замок
    with lock:
        arr[index] = arr[index] ** 2

    shm.close()

if __name__ == '__main__':

    #массив
    data = [1, 2, 3]

    arr = np.array(data, dtype=np.int32)

    #создание разделяемой памяти
    shm = shared_memory.SharedMemory(create=True, size=arr.nbytes)

    #создание массива поверх SharedMemory
    shared_arr = np.ndarray(arr.shape, dtype=arr.dtype, buffer=shm.buf)
    shared_arr[:] = arr[:]

    lock = Lock()

    #основной процесс
    processes = []

    for i in range(len(shared_arr)):
        p = Process(target=worker,
                    args=(shm.name, shared_arr.shape, shared_arr.dtype, i, lock))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    print(f'Результат: {shared_arr}')

    shm.close()
    shm.unlink()