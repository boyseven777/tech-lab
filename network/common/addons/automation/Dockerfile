# labauto - Ansible runner for the leaf-spine labs (EOS, NX-OS, NVUE collections)
FROM python:3.12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends openssh-client sshpass git jq \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir "ansible-core>=2.17,<2.19" paramiko ansible-pylibssh jmespath netaddr pybatfish \
    && ansible-galaxy collection install arista.eos cisco.nxos nvidia.nvue ansible.netcommon ansible.utils
# ansible-core 2.18 dropped the "yaml" stdout callback (it lived in community.general): use the built-in result format
ENV ANSIBLE_HOST_KEY_CHECKING=False ANSIBLE_CALLBACK_RESULT_FORMAT=yaml ANSIBLE_PYTHON_INTERPRETER=auto_silent
WORKDIR /work
CMD ["sleep", "infinity"]
