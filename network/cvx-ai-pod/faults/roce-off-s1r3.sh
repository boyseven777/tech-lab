# symptom: nothing is unreachable, but RoCE jobs that use rail 3 of SU1 report retransmits/timeouts under load (in a real Spectrum fabric)
# reveal: s1r3 lost "qos roce mode lossless" - no PFC on priority 3 and no ECN there: RoCE drops instead of pausing/marking on one rail leaf
apply()  { cfg s1r3 <<<$'nv unset qos roce\nnv config apply -y'; }
revert() { cfg s1r3 <<<$'nv set qos roce mode lossless\nnv config apply -y'; }
