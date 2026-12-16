#!/bin/bash
# Two pretend Wi-Fi modems inside a test machine, made of the kernel's simulated radios. The computer itself keeps only
# its own Wi-Fi card; the real network card becomes "the internet" behind both modems.
#   two-modems.sh up | cut home|office | mend home|office
# Needs hostapd dnsmasq-base iw nftables. Wi-Fi names: Home, Office; password: kooch1234
set -e
case $1 in
up)
  modprobe mac80211_hwsim radios=3; sleep 2
  nic=$(ip -o route show default | sed 's/.* dev \([^ ]*\).*/\1/' | head -1)
  for n in wan home office; do ip netns add $n; ip -n $n link set lo up; done
  nmcli device set "$nic" managed no; ip link set "$nic" netns wan
  ip -n wan addr add 10.0.2.15/24 dev "$nic"; ip -n wan link set "$nic" up; ip -n wan route add default via 10.0.2.2
  ip netns exec wan sysctl -qw net.ipv4.ip_forward=1
  W="ip netns exec wan nft"
  $W add table ip t; $W 'add chain ip t n { type nat hook postrouting priority 100 ; }'; $W 'add chain ip t f { type filter hook forward priority 0 ; }'
  $W add rule ip t n oifname "$nic" masquerade
  i=1
  for n in home office; do
    w=wlan$i; phy=$(cat /sys/class/net/$w/phy80211/name); nmcli device set $w managed no; iw phy $phy set netns name $n
    ip link add w-$n type veth peer name line netns $n; ip link set w-$n netns wan
    ip -n wan addr add 10.$i.0.1/24 dev w-$n; ip -n wan link set w-$n up; ip -n wan route add 192.168.$((50+i)).0/24 via 10.$i.0.2
    ip -n $n addr add 10.$i.0.2/24 dev line; ip -n $n link set line up; ip -n $n route add default via 10.$i.0.1
    ip -n $n addr add 192.168.$((50+i)).1/24 dev $w; ip netns exec $n sysctl -qw net.ipv4.ip_forward=1
    printf 'interface=%s\nssid=%s\nhw_mode=g\nchannel=%s\nwpa=2\nwpa_key_mgmt=WPA-PSK\nrsn_pairwise=CCMP\nwpa_passphrase=kooch1234\n' $w ${n^} $((i*5)) > /run/$n.conf
    ip netns exec $n hostapd -B /run/$n.conf > /dev/null
    ip netns exec $n dnsmasq --interface=$w --bind-interfaces --dhcp-range=192.168.$((50+i)).10,192.168.$((50+i)).50,1h --no-resolv --server=10.0.2.3 --pid-file=/run/$n.pid
    i=$((i+1))
  done ;;
cut) ip netns exec wan nft insert rule ip t f iifname "w-$2" drop ;;
mend) ip netns exec wan nft flush chain ip t f ;;
esac
