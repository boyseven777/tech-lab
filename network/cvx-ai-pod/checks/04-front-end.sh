# desc: front-end fabric is separate: servers reach each other's front-end NIC via fe1/fe2 only; compute fabric has no front-end routes
ping_ok "g11 eth5 -> g23 eth5 (front-end, SU1 -> SU2)" g11 172.31.2.3
expect "g11 sends front-end traffic out eth5" g11 "ip route get 172.31.2.3" "dev eth5"
expect_not "compute leaf s1r1 has no route to the front-end 172.31.0.0/16" s1r1 "sudo vtysh -c 'show ip route 172.31.2.0/24'" "via swp"
expect_not "front-end leaf fe1 has no route to compute rail 10.1.2.0/24" fe1 "sudo vtysh -c 'show ip route 10.1.2.0/24'" "via swp"
