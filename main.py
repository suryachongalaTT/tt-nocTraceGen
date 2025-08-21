import os
import sys
from dump_signals import DumpSignals
from parse_header import ParseHeader
from parse_trace_files import ParseTraceFile

def main():
    """Main function to run the script."""
    
    # Check if dump_signal executable exists
    if not os.path.exists("/proj_sw/user_dev/schongala/core-regr-tools/fsdb_parser/run/dump_signal"):
        print("Error: /proj_sw/user_dev/schongala/core-regr-tools/fsdb_parser/run/dump_signal not found!")
        print("Make sure you're running this script from the correct directory.")
        sys.exit(1)
    else:
        print("dump_signal executable found")
    # Check if input file exists
    input_file = "/proj_sw/user_dev/schongala/work/ParseFsdb/all_reads/niu_0_0_mst_input.fsdb"
    if not os.path.exists(input_file):
        print(f"Error: Input file not found: {input_file}")
        sys.exit(1)
    else:
        print("Input FSDB file found")

    # Create signal list: signal 36 + signals 54-88
    signal_list = [36] + list(range(54, 89))
    dump_signals = DumpSignals(signal_list, input_file)
    # Run the signal dumping
    success_count, error_count = dump_signals.dump_signal_range()
    print(f"Success count: {success_count}, Error count: {error_count}")

    # Exit with appropriate code
    if error_count == 0:
        print("\nAll signals processed successfully!")

        #Parse the header file and get the map of signal id to signal name
        header_file = "/proj_sw/user_dev/schongala/work/ParseFsdb/header.txt"
        parse_header = ParseHeader(header_file)
        signal_map = parse_header.parse_header_file()
        parse_header.print_signal_map(signal_map)

        #Parser the signal files and get the signal values
        parse_trace_file = ParseTraceFile(signal_map, signal_list)
        parse_trace_file.processTraceFile()


if __name__ == "__main__":
    main()