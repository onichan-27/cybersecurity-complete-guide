"""Week 11: turn your own Nmap XML output (nmap -oX scan.xml ...) into a table."""
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    sys.exit("Usage: python3 nmap_table.py scan.xml")

print(f"{'Host':<17}{'Port':<10}{'State':<10}{'Service':<18}Version")
for host in ET.parse(sys.argv[1]).getroot().findall("host"):
    address = host.find("address").get("addr")
    for port in host.findall("./ports/port"):
        service = port.find("service")
        info = service.attrib if service is not None else {}
        version = " ".join(filter(None, (info.get("product"), info.get("version"))))
        name = f"{port.get('portid')}/{port.get('protocol')}"
        print(f"{address:<17}{name:<10}{port.find('state').get('state'):<10}"
              f"{info.get('name', '-'):<18}{version or '-'}")
