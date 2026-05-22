#!/usr/bin/env python3
import os, csv, datetime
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
    container = content.viewManager.CreateContainerView(
        content.rootFolder, [vim.VirtualMachine], True)
    today = datetime.date.today()
    outfile = f"vm_report_{today}.csv"
    with open(outfile, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Name","Power","CPU","MemGB","IP","OS","Host"])
        for vm in container.view:
            s = vm.summary
            cfg = s.config
            rt = s.runtime
            ip = s.guest.ipAddress if s.guest else ""
            host = rt.host.name if rt.host else ""
            w.writerow([
                cfg.name,
                rt.powerState,
                cfg.numCpu,
                round((cfg.memorySizeMB or 0) / 1024, 1),
                ip or "",
                cfg.guestFullName or "",
                host
            ])
    print(f"Report saved: {outfile}  ({len(container.view)} VMs)")
    container.Destroy()
    Disconnect(si)

if __name__ == "__main__":
    main()
