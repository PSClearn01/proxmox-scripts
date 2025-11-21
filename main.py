#!/usr/bin/env python3

import subprocess
import shlex

def get_creation_args():
    """Gets container creation arguments from the user."""
    vmid = input("Enter the container ID (press Enter for default): ")
    hostname = input("Enter the container hostname (press Enter for default): ")
    template = input("Enter the container template (press Enter for default): ")
    storage = input("Enter the storage location (press Enter for default): ")
    memory = input("Enter the memory in MB (press Enter for default): ")
    swap = input("Enter the swap in MB (press Enter for default): ")
    cores = input("Enter the number of CPU cores (press Enter for default): ")
    disk_size = input("Enter the disk size (e.g., 8G) (press Enter for default): ")
    network_bridge = input("Enter the network bridge (press Enter for default): ")
    network_ip = input("Enter the network IP (dhcp or static IP) (press Enter for default): ")

    args = []
    if vmid: args.extend(["--vmid", vmid])
    if hostname: args.extend(["--hostname", hostname])
    if template: args.extend(["--template", template])
    if storage: args.extend(["--storage", storage])
    if memory: args.extend(["--memory", memory])
    if swap: args.extend(["--swap", swap])
    if cores: args.extend(["--cores", cores])
    if disk_size: args.extend(["--disk-size", disk_size])
    if network_bridge: args.extend(["--network-bridge", network_bridge])
    if network_ip: args.extend(["--network-ip", network_ip])
    return args

def get_cloning_args():
    """Gets container cloning arguments from the user."""
    template_vmid = input("Enter the template VMID to clone from (press Enter for default): ")
    new_vmid = input("Enter the new container ID (press Enter for default): ")
    hostname = input("Enter the new container hostname (press Enter for default): ")
    storage = input("Enter the storage location (press Enter for default): ")
    full_clone_str = input("Create a full clone? (y/n) (default: y): ")
    full_clone = full_clone_str.lower() != "n"

    args = []
    if template_vmid: args.extend(["--template-vmid", template_vmid])
    if new_vmid: args.extend(["--new-vmid", new_vmid])
    if hostname: args.extend(["--hostname", hostname])
    if storage: args.extend(["--storage", storage])
    if full_clone: args.append("--full")
    return args

def main():
    """
    Main function to guide the user through container creation.
    """
    print("Welcome to the Proxmox container management script.")
    print("How would you like to create a new container?")
    print("1. Create a new container from a template")
    print("2. Clone an existing container/template")

    while True:
        choice = input("Enter your choice (1 or 2): ")
        if choice in ["1", "2"]:
            break
        else:
            print("Invalid choice. Please enter 1 or 2.")

    multiple = input("Create multiple containers? (y/n) (default: n): ").lower() == "y"
    if multiple:
        try:
            count = int(input("Enter the number of containers to create: "))
        except ValueError:
            print("Invalid number. Defaulting to 1.")
            count = 1
    else:
        count = 1

    start_after_creation = input("Start container(s) after creation? (y/n) (default: n): ").lower() == "y"

    for i in range(count):
        print(f"\n--- Configuring container {i+1} of {count} ---")
        if choice == "1":
            print("\n--- Starting container creation from template ---\n")
            cmd = ["python3", "create_container.py"]
            cmd.extend(get_creation_args())
        elif choice == "2":
            print("\n--- Starting container cloning ---\n")
            cmd = ["python3", "clone_container.py"]
            cmd.extend(get_cloning_args())
        
        if start_after_creation:
            cmd.append("--start")
            
        # Add --wait flag to see the start status
        if start_after_creation:
            cmd.append("--wait")

        print("Executing command:", shlex.join(cmd))
        subprocess.run(cmd)

if __name__ == "__main__":
    main()
