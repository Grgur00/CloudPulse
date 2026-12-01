"""Execute every notebook cell in order using a clean project kernel."""
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
path = root/'notebooks/01_eda.ipynb'
notebook = nbformat.read(path,as_version=4)
client = NotebookClient(notebook,timeout=600,kernel_name='cloudpulse',
    resources={'metadata':{'path':str(root)}},allow_errors=False)
client.execute()
nbformat.write(notebook,path)
code_cells = [cell for cell in notebook.cells if cell.cell_type=='code']
assert all(cell.execution_count is not None for cell in code_cells)
assert not any(out.output_type=='error' for cell in code_cells for out in cell.outputs)
result = {'status':'passed','clean_kernel':True,'executed_code_cells':len(code_cells),
    'python_version':platform.python_version(),'executed_utc':datetime.now(timezone.utc).isoformat()}
(root/'reports/notebook_execution.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
