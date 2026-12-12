# desc: adaptive routing enabled on the compute fabric (Spectrum feature: config/show only on VX)
for n in s1r1 s2sp1 ss2; do expect "$n: adaptive routing enabled" "$n" "nv show router adaptive-routing" "enable\s+on"; done
