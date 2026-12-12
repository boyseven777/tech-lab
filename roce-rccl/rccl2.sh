#!/bin/sh
# Run an rccl-tests benchmark across the two lab CTs (rccl-a = CT 311 node2, rccl-b = CT 312 node0),
# one rank per iGPU, over Soft-RoCE (NET/IB rxe0). Install: /root/proof/rccl2.sh in both CTs.
# Usage: rccl2.sh [test] [rccl-tests args...]   e.g.  rccl2.sh all_reduce -b 8 -e 64M -f 4
#        NET=socket rccl2.sh all_gather ...     (TCP instead of RDMA)
T=${1:-all_reduce}; [ $# -gt 0 ] && shift
[ $# -eq 0 ] && set -- -b 8 -e 16M -f 4
NETENV="-x NCCL_IB_HCA=rxe0 -x NCCL_IB_GID_INDEX=1"
[ "${NET:-ib}" = socket ] && NETENV="-x NCCL_IB_DISABLE=1"
cd /root/proof/rccl-tests/build || exit 1
exec mpirun --allow-run-as-root --hostfile /root/proof/hosts -np 2 \
  --prtemca oob_tcp_if_include 10.10.10.0/24 --mca btl_tcp_if_include 10.10.10.0/24 --mca pml ob1 --mca btl tcp,self \
  -x HSA_OVERRIDE_GFX_VERSION=9.0.0 -x NCCL_SOCKET_IFNAME=vmbr0 $NETENV ${NCCL_DEBUG:+-x NCCL_DEBUG} \
  ./${T}_perf -g 1 -c 1 "$@"
