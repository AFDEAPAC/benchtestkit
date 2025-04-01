  #!/bin/bash 

    cmd="HIP_FORCE_DEV_KERNARG=1 /opt/rocm/bin/hipblaslt-bench --yaml tf32.yaml"
    eval "$cmd"
