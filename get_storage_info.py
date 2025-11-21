#!/usr/bin/env python3

from proxmoxer import ProxmoxAPI
from config import (
    PROXMOX_HOST,
    PROXMOX_USER,
    PROXMOX_PORT,
    PROXMOX_PASSWORD,
    PROXMOX_TOKEN_NAME,
    PROXMOX_TOKEN_VALUE,
    PROXMOX_NODE,
)


def get_proxmox_api():
    """Establishes a connection to the Proxmox API."""
    if PROXMOX_TOKEN_NAME and PROXMOX_TOKEN_VALUE:
        auth_params = {
            "user": f"{PROXMOX_USER}!{PROXMOX_TOKEN_NAME}",
            "token_value": PROXMOX_TOKEN_VALUE,
        }
    elif PROXMOX_USER and PROXMOX_PASSWORD:
        auth_params = {
            "user": PROXMOX_USER,
            "password": PROXMOX_PASSWORD,
        }
    else:
        print("Error: Please configure your credentials in config.py")
        exit(1)

    try:
        proxmox = ProxmoxAPI(
            PROXMOX_HOST,
            port=int(PROXMOX_PORT),
            verify_ssl=False,
            **auth_params,
        )
        return proxmox
    except Exception as e:
        print(f"Error connecting to Proxmox: {e}")
        exit(1)


if __name__ == "__main__":
    proxmox = get_proxmox_api()
    node = PROXMOX_NODE
    if not node or node == "your_proxmox_node":
        print("Error: Please set the PROXMOX_NODE in config.py.")
        exit(1)

    print(f"--- Storage configuration for node: {node} ---")
    try:
        storages = proxmox.nodes(node).storage.get()
        for storage in storages:
            print(f"Storage: {storage['storage']}")
            for key, value in storage.items():
                if key != 'storage':
                    print(f"  {key}: {value}")
            print("-" * 20)
    except Exception as e:
        print(f"Error getting storage configuration: {e}")
