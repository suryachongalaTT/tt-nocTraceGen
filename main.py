import os
import sys
import argparse
from dump_signals import DumpSignals
from parse_header import ParseHeader
from parse_trace_files import ParseTraceFile


class FsdbParser:
    """Class to handle FSDB file parsing operations."""
    
    def __init__(self, input_file=None, output_dir=None):
        """Initialize the FsdbParser with configuration.
        
        Args:
            input_file (str, optional): Path to the input FSDB file. 
                                      If None, uses default path.
            output_dir (str, optional): Path to the output directory.
                                      If None, uses default path.
        """
        self.dump_signal_executable = "/proj_sw/user_dev/schongala/core-regr-tools/fsdb_parser/run/dump_signal"
        self.input_file = input_file or "/proj_sw/user_dev/schongala/work/ParseFsdb/2x2/all_reads/niu_0_0_mst_intf.fsdb"
        self.output_dir = output_dir or "/proj_sw/user_dev/schongala/work/ParseFsdb/"
        self.header_file = "/proj_sw/user_dev/schongala/work/ParseFsdb/header.txt"
        
        # Extract testname from input file name
        self.testname = self._extract_testname(self.input_file)
        self.output_file = f"{self.output_dir}/{self.testname}.csv"
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
        
        print(f"Extracted testname: {self.testname}")
        print(f"Output File: {self.output_file}")
        print(f"Output directory created: {self.output_dir}")
        
        self.signal_list = [36] + list(range(54, 89))  # signal 36 + signals 54-88
    
    def _extract_testname(self, input_file_path):
        """Extract testname from input file path.
        
        Args:
            input_file_path (str): Path to the input FSDB file
            
        Returns:
            str: Extracted testname (e.g., 'niu_0_0_mst_intf' from 'niu_0_0_mst_intf.fsdb')
        """
        # Get the filename without directory path
        filename = os.path.basename(input_file_path)
        # Remove the .fsdb extension
        testname = os.path.splitext(filename)[0]
        return testname
    
    def check_executable_exists(self):
        """Check if the dump_signal executable exists."""
        if not os.path.exists(self.dump_signal_executable):
            print(f"Error: {self.dump_signal_executable} not found!")
            print("Make sure you're running this script from the correct directory.")
            return False
        else:
            print("dump_signal executable found")
            return True
    
    def check_input_file_exists(self):
        """Check if the input FSDB file exists."""
        if not os.path.exists(self.input_file):
            print(f"Error: Input file not found: {self.input_file}")
            return False
        else:
            print("Input FSDB file found")
            return True
    
    def dump_signals(self):
        """Dump signals from the FSDB file."""
        dump_signals = DumpSignals(self.signal_list, self.input_file)
        success_count, error_count = dump_signals.dump_signal_range()
        print(f"Success count: {success_count}, Error count: {error_count}")
        return success_count, error_count
    
    def parse_header_and_trace(self):
        """Parse the header file and trace files."""
        # Parse the header file and get the map of signal id to signal name
        parse_header = ParseHeader(self.header_file)
        signal_map = parse_header.parse_header_file()
        parse_header.print_signal_map(signal_map)
        
        # Parse the signal files and get the signal values
        parse_trace_file = ParseTraceFile(signal_map, self.signal_list)
        parse_trace_file.processTraceFile(self.output_file)
    
    def run(self):
        """Main method to run the FSDB parsing process."""
        # Check if dump_signal executable exists
        if not self.check_executable_exists():
            sys.exit(1)
        
        # Check if input file exists
        if not self.check_input_file_exists():
            sys.exit(1)
        
        # Run the signal dumping
        success_count, error_count = self.dump_signals()
        
        # Exit with appropriate code
        if error_count == 0:
            print("\nAll signals processed successfully!")
            self.parse_header_and_trace()
        else:
            print(f"\nProcessing completed with {error_count} errors.")


def main():
    """Main function to run the script."""
    # Set up command line argument parsing
    arg_parser = argparse.ArgumentParser(description='Parse FSDB files and extract signal data')
    arg_parser.add_argument('--input-file', '-i', 
                           help='Path to the input FSDB file',
                           default=None)
    arg_parser.add_argument('--output-dir', '-o', 
                           help='Path to the output directory',
                           default=None)

    args = arg_parser.parse_args()
    
    # Create parser instance with input file parameter
    parser = FsdbParser(input_file=args.input_file, output_dir=args.output_dir)
    parser.run()


if __name__ == "__main__":
    main()
