import os 
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file located within the working directory and returns its output or any error messages.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional arguments to pass to the Python script.",
            ),
        },
        required=["file_path"],
    ),
)

def run_python_file( working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    
    try:
        if args is None:
            args = []
        base_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(base_dir, file_path))
        # print(target_file)
        valid_target_file = os.path.commonpath([base_dir, target_file]) == base_dir

        if not os.path.exists(target_file) or os.path.isdir(target_file): 
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        if args:
            command.extend(args)
        python_process = subprocess.run(command, cwd= working_directory, capture_output=True, text= True, timeout=30)
        output_string = ""
        # if  python_process.returncode:
        #     output_string +=f"Process exited with code {python_process.returncode}"
        if not python_process.stdout and not python_process.stderr:
            output_string+= ("No output produced")
        else: 
            output_string +=f"STDOUT: {python_process.stdout}"
            output_string += f"STDERR: {python_process.stderr}"
        return output_string

    except Exception as e:
        raise RuntimeError(f"Error: {e}")