#!/usr/bin/env python3

from math import ceil
import re
import os
import sys
import glob
from collections import defaultdict, OrderedDict    

class ParseTraceFile:
    def __init__(self, signal_map, signal_list=None):
        self.signal_map = signal_map
        self.work_dir = "/proj_sw/user_dev/schongala/work/ParseFsdb"
        #self.output_csv = "/proj_sw/user_dev/schongala/work/ParseFsdb/signal_data.csv"
        # Default to signal 36 + signals 54-88 if not provided
        if signal_list is None:
            signal_list = [36] + list(range(54, 89))
        self.signal_list = signal_list

    def processTraceFile(self, output_file):
        # Step 2: Find trace files
        self.output_csv = output_file
        print("Step 2: Finding trace files...")
        trace_files = self.find_trace_files(self.work_dir, self.signal_list)
        
        if not trace_files:
            print("No trace files found!")
            sys.exit(1)
        
        print(f"Found {len(trace_files)} trace files")
        print()
        
        # Step 3: Merge signal data
        print("Step 3: Merging signal data...")
        timestamps, all_data, signal_names, signal_ids = self.merge_signal_data(trace_files, self.signal_map)
        
        if not timestamps:
            print("No data found in trace files!")
            sys.exit(1)
        
        print()
        
        # Step 4: Write CSV
        print("Step 4: Writing CSV file...")
        self.write_csv_file(timestamps, all_data, signal_names, signal_ids)
        
        print()
        print("CSV file generation complete!")
        print(f"Output file: {self.output_csv}")
        print(f"Time range: {min(timestamps)} to {max(timestamps)}")
        print(f"Total timestamps: {len(timestamps)}")
        print(f"Total signals: {len(signal_names)}")
    


    def parse_trace_file(self, trace_file_path, signal_id):
        """
        Parse a trace file and extract time-value pairs.
        
        Args:
            trace_file_path (str): Path to trace file
            signal_id (int): Signal ID for this trace
            
        Returns:
            dict: Dictionary mapping timestamp to value
        """
        time_values = {}
        
        try:
            with open(trace_file_path, 'r') as f:
                lines = f.readlines()
                
                # Skip header lines (first few lines starting with # or logDir)
                data_start = 0
                for i, line in enumerate(lines):
                    line = line.strip()
                    if not line.startswith('#') and not line.startswith('logDir'):
                        # This should be the first data line
                        data_start = i
                        break
                
                # Parse data lines
                for line_num, line in enumerate(lines[data_start:], data_start + 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                        
                    # Parse time and value
                    # Format: timestamp hex_value [optional_comment]
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            timestamp = int(parts[0])
                            value = parts[1]  # Keep as string to preserve hex format
                            time_values[timestamp] = value
                        except ValueError:
                            print(f"Warning: Could not parse line {line_num} in {trace_file_path}: {line}")
                            
        except FileNotFoundError:
            print(f"Warning: Trace file not found: {trace_file_path}")
            return {}
        except Exception as e:
            print(f"Error reading trace file {trace_file_path}: {str(e)}")
            return {}
        
        return time_values

    def find_trace_files(self, work_dir, signal_list):
        """
        Find all trace files for the specified signals.
        
        Args:
            work_dir (str): Working directory
            signal_list (list): List of signal IDs to find
            
        Returns:
            dict: Dictionary mapping signal_id to trace_file_path
        """
        trace_files = {}
        
        # Look in both the main work directory and ParseFsdb/output directory
        search_dirs = [
            self.work_dir,
            os.path.join(self.work_dir, "output")
        ]
        
        for sig_id in signal_list:
            found = False
            for search_dir in search_dirs:
                trace_file = os.path.join(search_dir, f"trace_sig{sig_id}")
                if os.path.exists(trace_file):
                    trace_files[sig_id] = trace_file
                    found = True
                    break
            
            if not found:
                print(f"Warning: Trace file not found for signal {sig_id}")
        
        return trace_files

    def merge_signal_data(self, trace_files, signal_map):
        """
        Merge all signal data by timestamp.
        
        Args:
            trace_files (dict): Dictionary of signal_id -> trace_file_path
            signal_map (dict): Dictionary of signal_id -> signal_name
            
        Returns:
            tuple: (all_timestamps_sorted, signal_data_by_time, ordered_signal_names)
        """
        
        # Dictionary to store all signal data: timestamp -> {signal_id: value}
        all_data = defaultdict(dict)
        
        print("Processing trace files...")
        
        # Read each trace file
        for signal_id, trace_file in trace_files.items():
            print(f"  Reading signal {signal_id}...")
            time_values = self.parse_trace_file(trace_file, signal_id)
            
            # Add to merged data
            for timestamp, value in time_values.items():
                all_data[timestamp][signal_id] = value
        
        # Get all unique timestamps and sort them
        all_timestamps = sorted(all_data.keys())
        
        # Get ordered signal names (by signal ID)
        ordered_signal_ids = sorted([sid for sid in trace_files.keys() if sid in signal_map])
        ordered_signal_names = [signal_map[sid] for sid in ordered_signal_ids]
        
        print(f"Found {len(all_timestamps)} unique timestamps")
        print(f"Found {len(ordered_signal_names)} signals")
        
        return all_timestamps, all_data, ordered_signal_names, ordered_signal_ids

    def write_csv_file(self, timestamps, all_data, signal_names, signal_ids):
        """
        Write the merged data to a CSV file.
        
        Args:
            timestamps (list): Sorted list of timestamps
            all_data (dict): Dictionary of timestamp -> {signal_id: value}
            signal_names (list): Ordered list of signal names
            signal_ids (list): Ordered list of signal IDs (corresponding to signal_names)
        """
        
        print(f"Writing CSV file: {self.output_csv}")
        
        try:
            with open(self.output_csv, 'w') as f:
                # Write header
                header = ['time'] + signal_names
                f.write(','.join(header) + '\n')
                
                # Write data rows
                for timestamp in timestamps:
                    # Check if signal 88 exists at this timestamp and has value 0x1
                    if 88 in all_data[timestamp] and all_data[timestamp][88] == '0x1':
                        #timestampe is in femtoseconds so convert to nanoseconds
                        timestamp_ns = round(timestamp / pow(10, 6))
                        row = [str(timestamp_ns)]
                        print(f"Adding row for timestamp {timestamp_ns} (signal 88 = 0x1)")
                        
                        # Add value for each signal
                        for signal_id in signal_ids:
                            if signal_id in all_data[timestamp]:
                                value = all_data[timestamp][signal_id]
                            else:
                                value = '0x0'  # Default value if no value at this timestamp
                            row.append(value)
                        
                        f.write(','.join(row) + '\n')
            
            print(f"Successfully wrote {len(timestamps)} rows to {self.output_csv}")
            
        except Exception as e:
            print(f"Error writing CSV file {self.output_csv}: {str(e)}")
