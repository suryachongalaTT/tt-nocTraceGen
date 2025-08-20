#!/usr/bin/env python3

import subprocess
import os
import sys

class DumpSignals:
    def __init__(self, signal_list=None, fsdbFile="/proj_sw/user_dev/schongala/work/ParseFsdb/niu_mst_if_input.fsdb"):
        # For backward compatibility, accept start_sig and end_sig as well
        if signal_list is None:
            signal_list = list(range(54, 89))  # Default to 54-88
        self.signal_list = signal_list
        self.fsdbFile = fsdbFile
        self.work_dir = "/proj_sw/user_dev/schongala/work/ParseFsdb"
        self.output_dir = os.path.join(self.work_dir, "output")

    def dump_signal_range(self):
        """
        Run dump_signal command for a list of signal numbers and save outputs to files.
        """
        
        # Base command parts
        base_cmd = ["/proj_sw/user_dev/schongala/core-regr-tools/fsdb_parser/run/dump_signal", "-f", self.fsdbFile, "-i"]
        

        os.chdir(self.work_dir)
        
        print(f"Running dump_signal for signals: {self.signal_list}...")
        print(f"Working directory: {os.getcwd()}")
        
        success_count = 0
        error_count = 0
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        for sig_num in self.signal_list:
            output_filename = f"trace_sig{sig_num}"
            
            try:
                # Build the complete command
                cmd = base_cmd + [str(sig_num)]
                
                print(f"Processing signal {sig_num}... ", end="", flush=True)
                
                # Run the command and capture output
                result = subprocess.run(
                    cmd, 
                    capture_output=True, 
                    text=True, 
                    timeout=60  # 60 second timeout per command
                )
                
                if result.returncode == 0:
                    # Write stdout to the output file
                    with open(os.path.join(self.output_dir, output_filename), 'w') as f:
                        f.write(result.stdout)
                    
                    # If there's stderr content but command succeeded, we might want to log it
                    if result.stderr.strip():
                        print(f"✓ (with warnings - check {output_filename}.log)")
                        with open(os.path.join(self.output_dir, f"{output_filename}.log"), 'w') as f:
                            f.write("STDERR:\n")
                            f.write(result.stderr)
                    else:
                        print("✓")
                    
                    success_count += 1
                    
                else:
                    print(f"✗ (exit code: {result.returncode})")
                    # Log the error
                    error_filename = os.path.join(self.output_dir, f"error_sig{sig_num}.log")
                    with open(error_filename, 'w') as f:
                        f.write(f"Command failed with exit code: {result.returncode}\n")
                        f.write(f"Command: {' '.join(cmd)}\n\n")
                        f.write("STDOUT:\n")
                        f.write(result.stdout)
                        f.write("\nSTDERR:\n")
                        f.write(result.stderr)
                    
                    error_count += 1
                    
            except subprocess.TimeoutExpired:
                print(f"✗ (timeout)")
                error_count += 1
                with open(os.path.join(self.output_dir, f"timeout_sig{sig_num}.log"), 'w') as f:
                    f.write(f"Command timed out after 60 seconds\n")
                    f.write(f"Command: {' '.join(cmd)}\n")
                    
            except Exception as e:
                print(f"✗ (error: {str(e)})")
                error_count += 1
                with open(os.path.join(self.output_dir, f"exception_sig{sig_num}.log"), 'w') as f:
                    f.write(f"Exception occurred: {str(e)}\n")
                    f.write(f"Command: {' '.join(cmd)}\n")
        
        print(f"\nSummary:")
        print(f"  Successful: {success_count}")
        print(f"  Failed: {error_count}")
        print(f"  Total: {success_count + error_count}")
        
        if success_count > 0:
            print(f"\nOutput files created for signals: {sorted(self.signal_list)}")
        
        if error_count > 0:
            print(f"Error logs created for failed signals (check *.log files)")
        
        return success_count, error_count


