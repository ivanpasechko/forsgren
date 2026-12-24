terraform {
  required_version = ">= 1.6"
  required_providers {
    proxmox = {
      source  = "bpg/proxmox"
      version = "~> 0.78.0"
    }
  }
}

provider "proxmox" {
  endpoint = var.endpoint
}

resource "proxmox_virtual_environment_vm" "forsgren" {
  name      = "forsgren-observability"
  node_name = var.node_name
  vm_id     = var.vm_id

  clone {
    vm_id = var.template_id
    full  = true
  }

  cpu {
    cores = 4
  }

  memory {
    dedicated = 8192
  }

  agent {
    enabled = true
  }

  network_device {
    bridge = var.bridge
  }

  initialization {
    datastore_id = var.datastore
    ip_config {
      ipv4 {
        address = var.ip_cidr
        gateway = var.gateway
      }
    }
    user_account {
      username = "devops"
      keys     = [var.ssh_public_key]
    }
  }
}

output "ansible_host" {
  value = split("/", var.ip_cidr)[0]
}
