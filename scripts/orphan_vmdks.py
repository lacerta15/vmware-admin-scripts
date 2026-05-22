#!/usr/bin/env python3
import os
from pyVim.connect import SmartConnect, Disconnect
from pyVmomi import vim
import ssl

def get_si():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return SmartConnect(
        host=os.environ["VCENTER_HOST"],
        user=os.environ["VCENTER_USER"],
        pwd=os.environ["VCENTER_PASS"],
        sslContext=ctx
    )

def main():
    si = get_si()
    content = si.RetrieveContent()
    registered = set()
    vms = content.viewManager.CreateContainerView(
        content.rootFolder, [vim.VirtualMachine], True)
    for vm in vms.view:
        for dev in vm.config.hardware.device:
            if isinstance(dev, vim.vm.device.VirtualDisk):
                if hasattr(dev.backing, "fileName"):
                    registered.add(dev.backing.fileName)
    vms.Destroy()
    print(f"Registered VMDKs: {len(registered)}")
    print("Tip: compare against datastores to find orphans.")
    Disconnect(si)

if __name__ == "__main__":
    main()
