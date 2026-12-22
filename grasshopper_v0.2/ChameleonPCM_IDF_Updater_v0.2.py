"""
Update the HeatBalanceAlgorithm to ConductionFiniteDifference in an IDF file.

Inputs:
    x: Path to the input IDF file (idf_file_path)

Output:
    a: Path to the updated IDF file
"""

import os
import re

# Input variable
idf_file_path = IDF

# Read the IDF file
with open(idf_file_path, 'r') as f:
    file_content = f.read()

# Define the new HeatBalanceAlgorithm snippet
new_algorithm = """HeatBalanceAlgorithm,
    ConductionFiniteDifference;"""

# Remove existing HeatBalanceAlgorithm object using regex
file_content_updated = re.sub(
    r'HeatBalanceAlgorithm,.*?;', 
    new_algorithm, 
    file_content, 
    flags=re.DOTALL
)

# If no HeatBalanceAlgorithm existed before, append the new one
if 'HeatBalanceAlgorithm' not in file_content:
    file_content_updated += "\n\n" + new_algorithm

# Create updated file name
idf_file_dir, idf_file_name = os.path.split(idf_file_path)
output_file_path = os.path.join(
    idf_file_dir, 
    os.path.splitext(idf_file_name)[0] + '_updated.idf'
)

# Save updated IDF file
with open(output_file_path, 'w') as f:
    f.write(file_content_updated)

# Output the path to the updated IDF file
New_IDF = output_file_path