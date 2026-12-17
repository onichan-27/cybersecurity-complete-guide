"""Week 6: check whether TCP ports accept a connection. Use only on your own lab.

Usage: python3 port_check.py 127.0.0.1 22 80 3000
"""
import argparse
import socket


def check(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return "open"
    except ConnectionRefusedError:
        return "closed"
    except TimeoutError:
        return "no reply (filtered or host down)"
    except OSError as error:
        return f"error: {error}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("ports", nargs="+", type=int)
    args = parser.parse_args()
    for port in args.ports:
        print(f"{args.host}:{port:<6} {check(args.host, port)}")


if __name__ == "__main__":
    main()
