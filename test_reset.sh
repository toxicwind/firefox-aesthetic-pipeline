#!/bin/bash
set -x
echo "STDOUT_REALLY_WORKS"
./fx profile
./fx reset
ls -la reset_output.txt
