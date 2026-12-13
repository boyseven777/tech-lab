# symptom: nothing is unreachable, but RoCE jobs on p1l2 report retransmits/timeouts under load (in a real Spectrum fabric)
# reveal: p1l2 lost "qos roce mode lossless" - no PFC on priority 3 and no ECN, so RoCE drops instead of pausing/marking there
apply()  { cfg p1l2 <<<$'nv unset qos roce\nnv config apply -y'; }
revert() { cfg p1l2 <<<$'nv set qos roce mode lossless\nnv config apply -y'; }
