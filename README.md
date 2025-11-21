# Directory Overview

This directory is intended to store scripts and other files related to the management and automation of Proxmox Virtual Environment (PVE).

# Key Files

*   `create_container.py`: A Python script for creating Proxmox LXC containers.
*   `clone_container.py`: A Python script for cloning existing Proxmox LXC containers.
*   `proxmox_utils.py`: A Python module containing utility functions for interacting with the Proxmox API.
*   `main.py`: A unified frontend script for managing Proxmox LXC containers (creation and cloning).
*   `requirements.txt`: Contains the Python dependencies for the scripts in this directory.

# Usage

## Prerequisites

1.  **Proxmox Environment:** You need a working Proxmox VE installation.
2.  **Python:** Python 3 is required.
3.  **Dependencies:** Install the required Python packages:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Configuration:** The scripts use a `config.py` file for Proxmox API authentication. You need to fill in your credentials in this file.

    Create a file named `config.py` in the same directory as the scripts and add the following content:

    ```python
    # --- Proxmox Configuration ---
    # It's recommended to use a configuration file for credentials for better security.
    # Please fill in your Proxmox credentials below.

    # Proxmox host (IP address or hostname)
    PROXMOX_HOST = "your_proxmox_host"

    # Proxmox port (default: 8006)
    PROXMOX_PORT = 8006

    # Proxmox user
    PROXMOX_USER = "your_user@pam"

    # Proxmox password (leave empty if using API token)
    PROXMOX_PASSWORD = ""

    # Proxmox API token name (leave empty if using password)
    PROXMOX_TOKEN_NAME = "your_token_name"

    # Proxmox API token value (leave empty if using password)
    PROXMOX_TOKEN_VALUE = "your_token_value"

    # Proxmox node
    PROXMOX_NODE = "your_proxmox_node"
    ```

    You can choose to authenticate with a username/password or with an API token.

    **Option 1: Username and Password**
    Fill in `PROXMOX_HOST`, `PROXMOX_USER`, and `PROXMOX_PASSWORD`.

    **Option 2: API Token**
    Fill in `PROXMOX_HOST`, `PROXMOX_USER`, `PROXMOX_TOKEN_NAME`, and `PROXMOX_TOKEN_VALUE`.

## `main.py`

This is the primary script to use for creating or cloning containers. It provides a unified interface and allows for creating multiple containers in a single run, with options to start them after creation.

### Running the Script

```bash
python3 main.py
```

The script will guide you through the process, asking you to choose between creating from a template or cloning, and then prompting for the necessary details.

## `create_container.py`

This script allows you to create Proxmox LXC containers from a template. It can be run interactively or with command-line arguments.

### Running the Script

**Interactive Mode (default if no arguments or `-i` is provided):**

```bash
python3 create_container.py
```

The script will prompt you to enter the container settings interactively. Default values are provided for optional settings; press Enter to accept them.

**Command-Line Arguments:**

```bash
python3 create_container.py --vmid <ID> --hostname <NAME> --template <TEMPLATE> --storage <STORAGE> [OPTIONS]
```

**Options:**

*   `--vmid <ID>`: The container ID.
*   `--hostname <NAME>`: The container hostname.
*   `--template <TEMPLATE>`: The container template (e.g., `local:vztmpl/ubuntu-22.04-standard_22.04-1_amd64.tar.gz`).
*   `--storage <STORAGE>`: The storage location.
*   `--memory <MB>`: The memory in MB (default: 512).
*   `--swap <MB>`: The swap in MB (default: 512).
*   `--cores <NUM>`: The number of CPU cores (default: 1).
*   `--disk-size <SIZE>`: The size of the root disk (e.g., `8G`) (default: `8G`).
*   `--network-bridge <BRIDGE>`: The network bridge (default: `vmbr0`).
*   `--network-ip <IP>`: The network IP (`dhcp` or a static IP) (default: `dhcp`).
*   `--start`: Start the container after creation.
*   `--wait`: Wait for creation to complete.
*   `-i, --interactive`: Run in interactive mode.

## `clone_container.py`

This script allows you to clone an existing Proxmox LXC container or template. It can be run interactively or with command-line arguments.

### Running the Script

**Interactive Mode (default if no arguments or `-i` is provided):**

```bash
python3 clone_container.py
```

The script will prompt you to enter the cloning settings interactively. Default values are provided for optional settings; press Enter to accept them.

**Command-Line Arguments:**

```bash
python3 clone_container.py --template-vmid <SOURCE_ID> --new-vmid <NEW_ID> --hostname <NAME> --storage <STORAGE> [OPTIONS]
```

**Options:**

*   `--template-vmid <SOURCE_ID>`: The VMID of the template to clone from.
*   `--new-vmid <NEW_ID>`: The desired ID for the new container.
*   `--hostname <NAME>`: The new container hostname.
*   `--storage <STORAGE>`: The storage location for the new container's disk.
*   `--full`: Create a full clone (otherwise, a linked clone is created).
*   `--start`: Start the container after cloning.
*   `--wait`: Wait for cloning to complete.
*   `-i, --interactive`: Run in interactive mode.

## `proxmox_utils.py`

This module contains helper functions used by `create_container.py` and `clone_container.py` for common Proxmox API interactions, such as getting the next available VMID, finding the best storage, and retrieving template information.
