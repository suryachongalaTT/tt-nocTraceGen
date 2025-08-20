#!/usr/bin/env python3

import re
import os
import sys

class ParseHeader:
    def __init__(self, header_file_path):
        self.header_file_path = header_file_path
        self.signal_map = {}

    def parse_header_file(self):
        """
        Parse the header.txt file and create a mapping of signal_id to signal_name.
        
        Args:
            header_file_path (str): Path to the header.txt file
            
        Returns:
            dict: Dictionary mapping signal_id to processed signal_name
        """
        
        try:
            with open(self.header_file_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    
                    # Look for lines that contain signal definitions
                    # Format: <Var>  signal_name[bit_range]  signal_id
                    if line.startswith('<Var>'):
                        # Use regex to extract signal name and ID
                        # Pattern matches: <Var>  signal_name[optional_bit_range]  signal_id
                        pattern = r'<Var>\s+([^\s]+(?:\[[^\]]+\])?)\s+(\d+)'
                        match = re.match(pattern, line)
                        
                        if match:
                            signal_name = match.group(1)
                            signal_id = int(match.group(2))
                            
                            # Process signal name based on ID
                            processed_name = self.process_signal_name(signal_name, signal_id)
                            
                            self.signal_map[signal_id] = processed_name
                            
                        else:
                            print(f"Warning: Could not parse line {line_num}: {line}")
                            
        except FileNotFoundError:
            print(f"Error: File not found: {self.header_file_path}")
            return None
        except Exception as e:
            print(f"Error reading file {self.header_file_path}: {str(e)}")
            return None
        
        return self.signal_map

    def process_signal_name(self, signal_name, signal_id):
        """
        Process signal name according to the requirements:
        - Add "source_" prefix for signals 76-81
        - Add "target_" prefix for signals 82-87
        - Remove "<Var>" if present (though it shouldn't be in the extracted name)
        
        Args:
            signal_name (str): Original signal name
            signal_id (int): Signal ID number
            
        Returns:
            str: Processed signal name
        """
        
        # Remove <Var> if somehow present (should already be removed by regex)
        processed_name = signal_name.replace('<Var>', '').strip()
        
        # Add prefixes based on signal ID ranges
        if 76 <= signal_id <= 81:
            processed_name = f"source_{processed_name}"
        elif 82 <= signal_id <= 87:
            processed_name = f"target_{processed_name}"
        
        return processed_name

    def print_signal_map(self, signal_map, start_id=None, end_id=None):
        """
        Print the signal mapping in a readable format.
        
        Args:
            signal_map (dict): Dictionary of signal_id -> signal_name
            start_id (int, optional): Start ID for filtering
            end_id (int, optional): End ID for filtering
        """
        
        if not self.signal_map:
            print("No signals to display")
            return
        
        # Filter signals if range specified
        if start_id is not None and end_id is not None:
            filtered_signals = {k: v for k, v in self.signal_map.items() 
                            if start_id <= k <= end_id}
        else:
            filtered_signals = self.signal_map
        
        if not filtered_signals:
            print(f"No signals found in range {start_id}-{end_id}")
            return
        
        print("Signal ID -> Signal Name Mapping:")
        print("=" * 50)
        
        # Sort by signal ID for better readability
        for signal_id in sorted(filtered_signals.keys()):
            signal_name = filtered_signals[signal_id]
            print(f"{signal_id:3d} -> {signal_name}")

    def save_signal_map_to_file(self, signal_map, output_file):
        """
        Save the signal mapping to a file.
        
        Args:
            signal_map (dict): Dictionary of signal_id -> signal_name
            output_file (str): Output file path
        """
        
        try:
            with open(output_file, 'w') as f:
                f.write("# Signal ID to Signal Name Mapping\n")
                f.write("# Generated from ParseFsdb/header.txt\n")
                f.write("#\n")
                f.write("# Format: signal_id,signal_name\n")
                f.write("#\n")
                
                # Sort by signal ID
                for signal_id in sorted(self.signal_map.keys()):
                    signal_name = self.signal_map[signal_id]
                    f.write(f"{signal_id},{signal_name}\n")
                    
            print(f"Signal mapping saved to: {output_file}")
            
        except Exception as e:
            print(f"Error saving to file {output_file}: {str(e)}")

# def main():
#     """Main function."""
    
#     # Set up paths
#     work_dir = "/proj_sw/user_dev/schongala/work"
#     header_file = os.path.join(work_dir, "ParseFsdb", "header.txt")
#     output_file = os.path.join(work_dir, "signal_mapping.csv")
    
#     print(f"Parsing header file: {header_file}")
#     print()
    
#     # Parse the header file
#     signal_map = parse_header_file(header_file)
    
#     if signal_map is None:
#         sys.exit(1)
    
#     print(f"Successfully parsed {len(signal_map)} signals\n")
    
#     # Print all signals
#     print("All signals:")
#     print_signal_map(signal_map)
#     print()
    
#     # Print signals in the specific range mentioned (54-88)
#     print("Signals 54-88 (dump range):")
#     print_signal_map(signal_map, 54, 88)
#     print()
    
#     # Print specifically the source/target signals
#     print("Source signals (76-81):")
#     print_signal_map(signal_map, 76, 81)
#     print()
    
#     print("Target signals (82-87):")
#     print_signal_map(signal_map, 82, 87)
#     print()
    
#     # Save to CSV file
#     save_signal_map_to_file(signal_map, output_file)
    
#     # Return the signal map for potential use as a module
#     return signal_map

# if __name__ == "__main__":
#     signal_map = main()
