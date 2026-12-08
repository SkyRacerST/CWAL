import csv
import os
import datetime

LOG_FILE = "history.csv"

def log_to_csv(interface: str, edges: str, start: str, algo: str, result: str, is_error: bool):
    """
    Записывает результат работы программы в CSV файл.
    Если файла нет, создает его и пишет заголовки.
    """
    file_exists = os.path.isfile(LOG_FILE)
    
    # Определяем текущее время
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Если это ошибка, очищаем переносы строк для CSV
    clean_result = result.replace("\n", " | ") if result else ""
    
    with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';') # Используем ; так как в русском Excel запятая - это разделитель дробей
        
        if not file_exists:
            writer.writerow(["Дата и время", "Интерфейс", "Рёбра", "Старт", "Алгоритм", "Результат/Ошибка", "Статус"])
            
        status = "Ошибка" if is_error else "Успех"
        writer.writerow([now, interface, edges, start, algo, clean_result, status])