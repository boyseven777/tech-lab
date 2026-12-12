# desc: the dragonfly trade-off: between two groups there is exactly ONE minimal path (a fat-tree would give ECMP)
expect_count "r11 -> group 3 subnet 10.3.3.0/24: single next hop" r11 "show ip route 10.3.3.0/24" "via 10\." 1
