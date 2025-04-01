#!/bin/bash
# For loop with number range
for i in {0..999}
do
    ./hip-stream -e --std -s $((256 * 1024 * 1024))
done

