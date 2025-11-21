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


from proxmox_utils import get_next_vmid, get_best_storage, get_templates, start_container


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








# --- Container Creation ---


def create_container(


    proxmox,


    node,


    vmid,


    hostname,


    template,


    storage,


    memory=512,


    swap=512,


    cores=1,


    disk_size="8G",


    network_bridge="vmbr0",


    network_ip="dhcp",


):


    """


    Creates a new Proxmox LXC container.





    :param proxmox: An authenticated ProxmoxAPI object.


    :param node: The Proxmox node to create the container on.


    :param vmid: The desired ID for the new container.


    :param hostname: The hostname for the new container.


    :param template: The container template to use (e.g., 'local:vztmpl/ubuntu-22.04-standard_22.04-1_amd64.tar.gz').


    :param storage: The storage location for the container's disk (e.g., 'local-lvm').


    :param memory: The amount of RAM in MB.


    :param swap: The amount of swap in MB.


    :param cores: The number of CPU cores.


    :param disk_size: The size of the root disk (e.g., '8G').


    :param network_bridge: The network bridge for the container.


    :param network_ip: The IP address configuration ('dhcp' or a static IP like '192.168.1.100/24').


    :return: The task ID of the creation task.


    """


    try:


        storage_type = get_storage_type(proxmox, node, storage)


        if not storage_type:


            print(f"Error: Could not determine the type of storage '{storage}'.")


            return None





        config = {


            "vmid": vmid,


            "hostname": hostname,


            "ostemplate": template,


            "memory": memory,


            "swap": swap,


            "cores": cores,


            "net0": f"name=eth0,bridge={network_bridge},ip={network_ip}",


        }





        # Format rootfs based on storage type


        storage_type = get_storage_type(proxmox, node, storage)


        if not storage_type:


            print(f"Error: Could not determine the type of storage '{storage}'.")


            return None





        if storage_type in ["dir", "nfs"]:


            config["rootfs"] = f"volume={storage},size={disk_size}"


        else:


            # For block storage, Proxmox expects the size without the 'G' suffix


            config["rootfs"] = f"{storage}:{disk_size.upper().replace('G', '')}"





        # Create the container


        task_id = proxmox.nodes(node).lxc.create(**config)


        print(f"Container creation task started with ID: {task_id}")


        return task_id





    except Exception as e:


        print(f"Error creating container: {e}")


        return None








def main():


    proxmox = get_proxmox_api()


    node = PROXMOX_NODE


    if not node or node == "your_proxmox_node":


        print("Error: Please set the PROXMOX_NODE in config.py.")


        exit(1)


    print(f"Using Proxmox node: {node}")





    # --- Get Defaults ---


    next_vmid = get_next_vmid(proxmox)


    default_hostname = f"container-{next_vmid}" if next_vmid else ""


    templates = get_templates(proxmox, node)


    default_template = random.choice(templates) if templates else ""


    best_storage = get_best_storage(proxmox, node)





    parser = argparse.ArgumentParser(description="Create a new Proxmox LXC container.")


    parser.add_argument("--vmid", type=int, default=next_vmid, help="The container ID.")


    parser.add_argument("--hostname", default=default_hostname, help="The container hostname.")


    parser.add_argument("--template", default=default_template, help="The container template.")


    parser.add_argument("--storage", default=best_storage, help="The storage location.")


    parser.add_argument("--memory", type=int, default=512, help="The memory in MB.")


    parser.add_argument("--swap", type=int, default=512, help="The swap in MB.")


    parser.add_argument("--cores", type=int, default=1, help="The number of CPU cores.")


    parser.add_argument("--disk-size", default="8G", help="The size of the root disk.")


    parser.add_argument("--network-bridge", default="vmbr0", help="The network bridge.")


    parser.add_argument("--network-ip", default="dhcp", help="The network IP.")


    parser.add_argument("--start", action="store_true", help="Start the container after creation.")


    parser.add_argument("--wait", action="store_true", help="Wait for creation to complete.")


    parser.add_argument("-i", "--interactive", action="store_true", help="Run in interactive mode.")


    args = parser.parse_args()





    if args.interactive:


        vmid = input(f"Enter the container ID (default: {next_vmid}): ") or next_vmid


        hostname = input(f"Enter the container hostname (default: {default_hostname}): ") or default_hostname


        template = input(f"Enter the container template (default: {default_template}): ") or default_template


        storage = input(f"Enter the storage location (default: {best_storage}): ") or best_storage


        memory = input("Enter the memory in MB (default: 512): ") or 512


        swap = input("Enter the swap in MB (default: 512): ") or 512


        cores = input("Enter the number of CPU cores (default: 1): ") or 1


        disk_size = input("Enter the disk size (e.g., 8G) (default: 8G): ") or "8G"


        network_bridge = input("Enter the network bridge (default: vmbr0): ") or "vmbr0"


        network_ip = input("Enter the network IP (dhcp or static IP) (default: dhcp): ") or "dhcp"


        wait_str = input("Wait for creation to complete? (y/n) (default: n): ")


        wait = wait_str.lower() == "y"


        start_str = input("Start container after creation? (y/n) (default: n): ")


        start = start_str.lower() == "y"


    else:


        vmid = args.vmid


        hostname = args.hostname


        template = args.template


        storage = args.storage


        memory = args.memory


        swap = args.swap


        cores = args.cores


        disk_size = args.disk_size


        network_bridge = args.network_bridge


        network_ip = args.network_ip


        wait = args.wait


        start = args.start





    print(f"Attempting to create container {vmid} on node {node}...")


    task_id = create_container(


        proxmox,


        node=node,


        vmid=int(vmid),


        hostname=hostname,


        template=template,


        storage=storage,


        memory=int(memory),


        swap=int(swap),


        cores=int(cores),


        disk_size=disk_size,


        network_bridge=network_bridge,


        network_ip=network_ip,


    )





    if task_id and wait:


        print("Waiting for container creation to complete...")


        while True:


            try:


                task_status = proxmox.nodes(node).tasks(task_id).status.get()


                if task_status["status"] != "running":


                    print(f"Container creation finished with status: {task_status['status']}")


                    if task_status["status"] == "OK" and start:


                        start_container(proxmox, node, vmid)


                    break


            except Exception as e:


                print(f"Error checking task status: {e}")


                break


            print("Container creation in progress...")


            time.sleep(2)


    elif task_id and start:


        print("Starting container...")


        start_container(proxmox, node, vmid)





# --- Main Execution ---


if __name__ == "__main__":


    main()




