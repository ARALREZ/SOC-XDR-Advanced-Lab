=== Fedora host baseline 2026-12-25T13:11:03+00:00 ===
fedora
2026-12-25T13:11:03+00:00
Fedora Linux 45 (Workstation Edition)
7.3.9-300.fc45.x86_64
 14:11:03 up  3:11,  1 user,  load average: 3.18, 3.02, 2.82
--- resources ---
16
               total        used        free      shared  buff/cache   available
Mem:            61Gi        19Gi        20Gi        83Mi        21Gi        42Gi
/dev/mapper/luks-9c82bdb9-7ab7-4d18-83ab-6067ea601805  259G  197G   61G  77% /
--- interfaces ---
lo               UNKNOWN        127.0.0.1/8 ::1/128 
wlp194s0         UP             192.168.200.56/24 fe80::1686:9b1c:52f8:9cc6/64 
enp195s0         DOWN           
br-699208df5812  DOWN           172.18.0.1/16 
docker0          DOWN           172.17.0.1/16 fe80::981c:94ff:fe48:5ec8/64 
virbr0           UP             192.168.122.1/24 
vnet7            UNKNOWN        fe80::fc54:ff:fedc:d4de/64 
vnet9            UNKNOWN        fe80::fc54:ff:fee6:2fdd/64 
vnet10           UNKNOWN        fe80::fc54:ff:fec9:dda8/64 
--- routes ---
default via 192.168.200.1 dev wlp194s0 proto dhcp src 192.168.200.56 metric 600 
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1 linkdown 
172.18.0.0/16 dev br-699208df5812 proto kernel scope link src 172.18.0.1 linkdown 
192.168.122.0/24 dev virbr0 proto kernel scope link src 192.168.122.1 
192.168.200.0/24 dev wlp194s0 proto kernel scope link src 192.168.200.56 metric 600 
--- reachability to lab ---
192.168.122.178 ping=ok
192.168.122.208 ping=ok
192.168.122.112 ping=ok
192.168.122.178:22 reachable
192.168.122.178:443 reachable
192.168.122.178:8080 reachable
192.168.122.178:1514 reachable
192.168.122.178:1515 reachable
192.168.122.178:55000 unreachable
192.168.122.178:9200 unreachable
192.168.122.208:22 reachable
--- git repos status summary ---
## main...origin/main
 M 00-lab-setup/README.md
 M 00-lab-setup/docs/00-ADVANCED-LAB-IMPLEMENTATION-PLAN.md
 M 00-lab-setup/docs/checklist-status.md
 M 00-lab-setup/docs/installation/README.md
 M 00-lab-setup/docs/prompts/ADV01-P00-INFRASTRUCTURE-READINESS-PROMPT.md
 M 00-lab-setup/inventory/hosts.md
?? 00-lab-setup/STATUS.md
?? 00-lab-setup/architecture/
?? 00-lab-setup/docs/infrastructure-verification.md
?? 00-lab-setup/docs/operational-safety-and-recovery.md
?? 00-lab-setup/docs/physical-server/
?? 00-lab-setup/docs/version-and-change-management.md
?? 00-lab-setup/docs/wazuh-foundation-integration.md
?? 00-lab-setup/evidence/
?? 01-ssh-incident-reconstruction/learning/03-ssh-incident-investigation-practice.md
?? 01-ssh-incident-reconstruction/learning/04-linux-terminal-operations.md
?? 01-ssh-incident-reconstruction/physical-server/
