#!/usr/bin/env python3
import os, sys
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
        content.rootFolder, [vim.HostSystem], True)
    print(f"{'HOST':<30} {'STATE':<12} {'CPU%':<8} {'MEM%':<8} {'VMs':<6}")
    print("-" * 70)
    for host in container.view:
        name = host.name
        state = host.runtime.connectionState
        summary = host.summary
        cpu_used = summary.quickStats.overallCpuUsage or 0
        cpu_total = summary.hardware.cpuMhz * summary.hardware.numCpuCores
        cpu_pct = round(cpu_used / cpu_total * 100, 1) if cpu_total else 0
        mem_used = summary.quickStats.overallMemoryUsage or 0
        mem_total = summary.hardware.memorySize // (1024*1024)
        mem_pct = round(mem_used / mem_total * 100, 1) if mem_total else 0
        vms = len(host.vm)
        print(f"{name:<30} {str(state):<12} {cpu_pct:<8} {mem_pct:<8} {vms:<6}")
    container.Destroy()
    Disconnect(si)

if __name__ == "__main__":
    main()
