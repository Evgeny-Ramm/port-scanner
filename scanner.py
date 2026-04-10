import socket
import sys
import threading
from queue import Queue
from datetime import datetime
from tqdm import tqdm

THREADS = 50

SERVICES = {
    20: "FTP-data",
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    111: "RPC",
    135: "RPC",
    139: "NetBIOS",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    993: "IMAPS",
    995: "POP3S",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    5900: "VNC",
    6379: "Redis",
    27017: "MongoDB",
    8000: "HTTP-alt",
    8080: "HTTP-alt",
}

def scan_port(host, port, timeout):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except:
        return False

def worker(host, queue, results, timeout, progress):
    while not queue.empty():
        port = queue.get()
        if scan_port(host, port, timeout):
            results.append(port)
        progress.update(1)
        queue.task_done()

def parse_ports(port_args):
    ports = []
    for arg in port_args:
        if '-' in arg:
            start, end = map(int, arg.split('-'))
            ports.extend(range(start, end + 1))
        else:
            ports.append(int(arg))
    return ports

def get_service_name(port):
    return SERVICES.get(port, "Unknown")

def save_results(filename, host, ports, results, timeout):
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"Результаты сканирования {host}\n")
        f.write(f"Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Таймаут: {timeout}с\n")
        f.write("-" * 40 + "\n")
        for port in ports:
            if port in results:
                service = get_service_name(port)
                f.write(f"[+] Порт {port} открыт ({service})\n")
            else:
                f.write(f"[-] Порт {port} закрыт\n")
        f.write("-" * 40 + "\n")
        f.write(f"Всего проверено портов: {len(ports)}\n")
        f.write(f"Открыто портов: {len(results)}\n")

def main():
    timeout = 1.0
    output_file = None
    host = None
    port_args = []

    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == "--timeout" and i + 1 < len(sys.argv):
            timeout = float(sys.argv[i + 1])
            i += 2
        elif arg in ("-o", "--output") and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        else:
            if host is None:
                host = arg
            else:
                port_args.append(arg)
            i += 1

    if host is None or not port_args:
        print("Использование: python scanner.py <хост> <порты> [--timeout <сек>] [-o <файл>]")
        print("Пример: python scanner.py 127.0.0.1 1-1000 --timeout 0.5 -o scan.txt")
        sys.exit(1)

    ports = parse_ports(port_args)
    print(f"Сканирование {host}... Всего портов: {len(ports)}, таймаут: {timeout}с")

    queue = Queue()
    for port in ports:
        queue.put(port)

    results = []
    threads = []

    # Создаём прогресс-бар
    with tqdm(total=len(ports), desc="Сканирование", unit="port") as progress:
        for _ in range(THREADS):
            t = threading.Thread(target=worker, args=(host, queue, results, timeout, progress))
            t.start()
            threads.append(t)

        for t in threads:
            t.join()

    results.sort()
    print("\nРезультаты:")
    for port in ports:
        if port in results:
            service = get_service_name(port)
            print(f"  [+] Порт {port} открыт ({service})")
        else:
            print(f"  [-] Порт {port} закрыт")

    if output_file:
        save_results(output_file, host, ports, results, timeout)
        print(f"\nРезультаты сохранены в {output_file}")

if __name__ == "__main__":
    main()
