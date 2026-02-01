from multiprocessing import shared_memory, Process, Lock
import array


# Функция работника
def square_worker(shared_name, lock, index):
    # Соединяемся с разделяемой памятью
    shm = shared_memory.SharedMemory(name=shared_name)
    # Преобразовываем её в массив целых чисел
    arr = array.array('i', shm.buf)

    # Блокируем доступ другим процессам
    with lock:
        # Берём число из заданного индекса
        num = arr[index]
        # Квадрат числа
        squared_num = num * num
        # Возвращаем результат назад в тот же индекс
        arr[index] = squared_num

    # Закрываем доступ к разделяемой памяти
    shm.close()


if __name__ == "__main__":
    # Исходный массив данных
    original_data = array.array('i', [1, 2, 3])

    # Создаем разделяемую память подходящего размера
    shm = shared_memory.SharedMemory(create=True, size=original_data.buffer_info()[1] * original_data.itemsize)

    # Копируем исходный массив в разделяемую память
    shared_arr = array.array('i', shm.buf)
    shared_arr[:] = original_data

    # Создаем замок (блокировку) для синхронизации доступа
    lock = Lock()

    # Списки процессов
    processes = []

    # Запускаем процессы
    for idx in range(len(original_data)):
        proc = Process(target=square_worker, args=(shm.name, lock, idx))
        processes.append(proc)
        proc.start()

    # Ждём завершение всех процессов
    for proc in processes:
        proc.join()

    # Открываем разделяемую память снова для получения обновленных данных
    updated_shared_arr = array.array('i', shm.buf)

    # Выводим результат
    print("Исходный массив:", original_data)
    print("Преобразованный массив:", updated_shared_arr)

    # Убираем разделяемую память
    shm.close()
    shm.unlink()