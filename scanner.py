#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# port_scanner.py
# Сканер портов с цветным выводом и настройкой таймаута.

import socket
import sys
import threading
from queue import Queue
from colorama import init, Fore, Style

init(autoreset=True)

THREADS = 50

def scan_port(host, port, timeout):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except:
        return False

def worker(host, queue, results, timeout):
    while not queue.empty():
        port = queue.get()
        if scan_port(host, port, timeout):
            results.append(port)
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

def main():
    if len(sys.argv) < 3:
        print("Использование: python scanner.py <хост> <порты> [--timeout <сек>]")
        print("Пример: python scanner.py 127.0.0.1 1-1000 --timeout 0.5")
        sys.exit(1)

    host = sys.argv[1]
    port_args = []
    timeout = 1.0

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--timeout" and i + 1 < len(sys.argv):
            timeout = float(sys.argv[i + 1])
            i += 2
        else:
            port_args.append(sys.argv[i])
            i += 1

    ports = parse_ports(port_args)
    print(f"{Fore.CYAN}Сканирование {host}... Всего портов: {len(ports)}, таймаут: {timeout}с{Style.RESET_ALL}")

    queue = Queue()
    for port in ports:
        queue.put(port)

    results = []
    threads = []
    for _ in range(THREADS):
        t = threading.Thread(target=worker, args=(host, queue, results, timeout))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    results.sort()
    print(f"\n{Fore.CYAN}Результаты:{Style.RESET_ALL}")
    for port in ports:
        if port in results:
            print(f"  {Fore.GREEN}[+] Порт {port} открыт{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}[-] Порт {port} закрыт{Style.RESET_ALL}")

    print(f"\n{Fore.CYAN}Открыто портов: {len(results)}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
