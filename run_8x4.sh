#!/bin/bash

# Run the script for 8x4
TEST_DIR=/proj_sw/user_dev/schongala/work/rtl_traces/8x4_all2all/tb_noc_vcs/separateFsdbs
OUTPUT_DIR=/proj_sw/user_dev/schongala/work/ParseFsdb/8x4_all2all

# Create output directory if it doesn't exist
if [ ! -d "$OUTPUT_DIR" ]; then
    mkdir -p $OUTPUT_DIR
    echo "Created output directory: $OUTPUT_DIR"
fi

for file in $TEST_DIR/*.fsdb; do
    echo "Processing $file"
    python main.py -i $file -o $OUTPUT_DIR > $OUTPUT_DIR/$(basename $file).log 2>&1
done
