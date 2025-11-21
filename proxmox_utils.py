#!/usr/bin/env python3

def get_next_vmid(proxmox):
    """Gets the next available VMID from the cluster."""
    try:
        return proxmox.cluster.nextid.get()
    except Exception as e:
        print(f"Error getting next VMID: {e}")
        return None


def get_best_storage(proxmox, node, content_type="rootdir"):
    """
    Gets the storage with the most free space that supports the given content type.

    :param proxmox: An authenticated ProxmoxAPI object.
    :param node: The Proxmox node to check for storage.
    :param content_type: The required content type for the storage (e.g., 'rootdir', 'images', 'vztmpl').
    :return: The name of the storage with the most free space, or None.
    """
    try:
        storages = proxmox.nodes(node).storage.get()
        best_storage = None
        max_avail = 0
        for storage in storages:
            if content_type in storage["content"] and storage["avail"] > max_avail:
                max_avail = storage["avail"]
                best_storage = storage["storage"]
        return best_storage
    except Exception as e:
        print(f"Error getting best storage: {e}")
        return None


def get_templates(proxmox, node):
    """
    Gets a list of available container templates from all active storage pools.

    :param proxmox: An authenticated ProxmoxAPI object.
    :param node: The Proxmox node to check for templates.
    :return: A list of template names.
    """
    try:
        templates = []
        storages = proxmox.nodes(node).storage.get()
        for storage in storages:
            if "vztmpl" in storage["content"]:
                try:
                    storage_templates = proxmox.nodes(node).storage(storage["storage"]).content.get(content="vztmpl")
                    for template in storage_templates:
                        templates.append(template["volid"])
                except Exception as e:
                    print(f"Error getting templates from storage {storage['storage']}: {e}")
        return templates
    except Exception as e:
        print(f"Error getting templates: {e}")
        return []


def get_cloneable_templates(proxmox, node):
    """
    Gets a list of available container templates that can be cloned.

    :param proxmox: An authenticated ProxmoxAPI object.
    :param node: The Proxmox node to check for templates.
    :return: A list of dicts with template info.
    """
    try:
        templates = []
        for container in proxmox.nodes(node).lxc.get():
            if container.get("template") == 1:
                templates.append(container)
        return templates
    except Exception as e:
        print(f"Error getting cloneable templates: {e}")
        return []


def start_container(proxmox, node, vmid):
    """
    Starts a Proxmox LXC container.

    :param proxmox: An authenticated ProxmoxAPI object.
    :param node: The Proxmox node where the container resides.
    :param vmid: The ID of the container to start.
    :return: The task ID of the start task, or None.
    """
    try:
        task_id = proxmox.nodes(node).lxc(vmid).status.start.post()
        print(f"Container start task started with ID: {task_id}")
        return task_id
    except Exception as e:
        print(f"Error starting container {vmid}: {e}")
        return None