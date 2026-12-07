import re
import os

filepath = r"D:\Ethnogen_V2\research paper\final\StableEGNN_Final.tex"
with open(filepath, 'r') as f:
    content = f.read()

tables = re.findall(r'\\begin\{table\}.*?\\end\{table\}', content, re.DOTALL)

table_names = [
    "table1_dataset.tex",
    "table2_benchmark.tex",
    "table3_generalization.tex",
    "table4_cutoff.tex",
    "table5_controls.tex"
]

tables_dir = r"D:\Ethnogen_V2\research paper\final\tables"

for i, table_content in enumerate(tables):
    if i < len(table_names):
        name = table_names[i]
        with open(os.path.join(tables_dir, name), 'w') as f:
            f.write(table_content)
        
        content = content.replace(table_content, f"\\input{{tables/{name}}}")

with open(filepath, 'w') as f:
    f.write(content)

print("Extracted tables successfully.")
