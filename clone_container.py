#!/usr/bin/env python3

import time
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


import argparse
from proxmox_utils import get_next_vmid, get_best_storage, get_cloneable_templates, start_container
import random

# --- Proxmox Connection ---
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
            verify_ssl=False,  # Set to True if you have a valid SSL certificate
            **auth_params,
        )
        return proxmox
    except Exception as e:
        print(f"Error connecting to Proxmox: {e}")
        exit(1)


def get_storage_type(proxmox, node, storage_name):
    """Retrieves the type of a specific storage pool."""
    try:
        storages = proxmox.nodes(node).storage.get()
        for storage in storages:
            if storage["storage"] == storage_name:
                return storage["type"]
        return None
    except Exception as e:
        print(f"Error retrieving storage type: {e}")
        return None


def get_vm_config(proxmox, node, vmid):
    """Retrieves the configuration of a specific VM/container."""
    try:
        config = proxmox.nodes(node).lxc(vmid).config.get()
        return config
    except Exception as e:
        print(f"Error retrieving VM/container configuration for VMID {vmid}: {e}")
        return None


# --- Container Cloning ---
def clone_container(
    proxmox,
    node,
    template_vmid,
    new_vmid,
    hostname,
    storage,
    full_clone=True,
):
    """
    Clones a new Proxmox LXC container from a template.

    :param proxmox: An authenticated ProxmoxAPI object.
    :param node: The Proxmox node to create the container on.
    :param template_vmid: The ID of the template to clone from.
    :param new_vmid: The desired ID for the new container.
    :param hostname: The hostname for the new container.
    :param storage: The storage location for the container's disk.
    :param full_clone: Whether to create a full clone (True) or a linked clone (False).
    :return: The task ID of the cloning task.
    """
    try:
        # Get template's rootfs storage
        template_config = get_vm_config(proxmox, node, template_vmid)
        if not template_config:
            return None

        template_rootfs = template_config.get("rootfs", "")
        # The rootfs string is typically in the format "storage:size" or "volume=storage,size=size"
        # We need to extract the storage name from it.
        if template_rootfs.startswith("volume="):
            # Example: "volume=local2,size=8G"
            template_storage_name = template_rootfs.split(",")[0].split("=")[1]
        else:
            # Example: "local2:8"
            template_storage_name = template_rootfs.split(":")[0]

        template_storage_type = get_storage_type(proxmox, node, template_storage_name)
        if not template_storage_type:
            print(f"Error: Could not determine the type of storage '{template_storage_name}' for template {template_vmid}.")
            return None

        if not full_clone:
            # Check target storage compatibility
            target_storage_type = get_storage_type(proxmox, node, storage)
            if target_storage_type in ["dir", "nfs"]:
                print(
                    f"Error: Linked clone feature is not available for target storage type '{target_storage_type}' "
                    f"on storage '{storage}'. Please choose a full clone or a different target storage type."
                )
                return None
            
            # Check source storage compatibility
            if template_storage_type in ["dir", "nfs"]:
                print(
                    f"Error: Linked clone feature is not available for source storage type '{template_storage_type}' "
                    f"on storage '{template_storage_name}' (template {template_vmid}). "
                    "Please choose a full clone or use a template from a storage type that supports linked clones."
                )
                return None
        # Define the clone configuration
        config = {
            "newid": new_vmid,
            "hostname": hostname,
            "full": 1 if full_clone else 0,
        }
        if full_clone:
            config["storage"] = storage

        # Clone the container
        task_id = proxmox.nodes(node).lxc(template_vmid).clone.post(**config)
        print(f"Container cloning task started with ID: {task_id}")
        return task_id

    except Exception as e:
        print(f"Error cloning container: {e}")
        return None


def main():
    proxmox = get_proxmox_api()
    node = PROXMOX_NODE
    if not node or node == "your_proxmox_node":
        print("Error: Please set the PROXMOX_NODE in config.py.")
        exit(1)
    print(f"Using Proxmox node: {node}")

    # --- Get Defaults ---
    cloneable_templates = get_cloneable_templates(proxmox, node)
    if not cloneable_templates:
        print("No cloneable templates found.")
        exit(1)

    default_template_vmid = random.choice(cloneable_templates)["vmid"] if cloneable_templates else ""
    next_vmid = get_next_vmid(proxmox)
    default_hostname = f"container-{next_vmid}" if next_vmid else ""
    best_storage = get_best_storage(proxmox, node)

    parser = argparse.ArgumentParser(description="Clone a Proxmox LXC container.")
    parser.add_argument("--template-vmid", type=int, default=default_template_vmid, help="The template VMID to clone from.")
    parser.add_argument("--new-vmid", type=int, default=next_vmid, help="The new container ID.")
    parser.add_argument("--hostname", default=default_hostname, help="The new container hostname.")
    parser.add_argument("--storage", default=best_storage, help="The storage location.")
    parser.add_argument("--full", action="store_true", help="Create a full clone.")
    parser.add_argument("--start", action="store_true", help="Start the container after cloning.")
    parser.add_argument("--wait", action="store_true", help="Wait for cloning to complete.")
    parser.add_argument("-i", "--interactive", action="store_true", help="Run in interactive mode.")
    args = parser.parse_args()

    if args.interactive:
        print("Available templates to clone:")
        for t in cloneable_templates:
            print(f"  - VMID: {t['vmid']}, Name: {t['name']}")
        template_vmid = input(f"Enter the template VMID to clone from (default: {default_template_vmid}): ") or default_template_vmid
        new_vmid = input(f"Enter the new container ID (default: {next_vmid}): ") or next_vmid
        hostname = input(f"Enter the new container hostname (default: {default_hostname}): ") or default_hostname
        storage = input(f"Enter the storage location (default: {best_storage}): ") or best_storage
        full_clone_str = input("Create a full clone? (y/n) (default: y): ")
        full_clone = full_clone_str.lower() != "n"
        wait_str = input("Wait for cloning to complete? (y/n) (default: n): ")
        wait = wait_str.lower() == "y"
        start_str = input("Start container after cloning? (y/n) (default: n): ")
        start = start_str.lower() == "y"
    else:
        template_vmid = args.template_vmid
        new_vmid = args.new_vmid
        hostname = args.hostname
        storage = args.storage
        full_clone = args.full
        wait = args.wait
        start = args.start

    print(f"Attempting to clone container {template_vmid} to {new_vmid} on node {node}...")
    task_id = clone_container(
        proxmox,
        node=node,
        template_vmid=int(template_vmid),
        new_vmid=int(new_vmid),
        hostname=hostname,
        storage=storage,
        full_clone=full_clone,
    )

    if task_id and wait:
        print("Waiting for container cloning to complete...")
        while True:
            try:
                task_status = proxmox.nodes(node).tasks(task_id).status.get()
                if task_status["status"] != "running":
                    print(f"Container cloning finished with status: {task_status['status']}")
                    if task_status["status"] == "OK" and start:
                        start_container(proxmox, node, new_vmid)
                    break
            except Exception as e:
                print(f"Error checking task status: {e}")
                break
            print("Container cloning in progress...")
            time.sleep(2)
    elif task_id and start:
        print("Starting container...")
        start_container(proxmox, node, new_vmid)

# --- Main Execution ---
if __name__ == "__main__":
    main()
