import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Runs a Python file write content to the file path",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the file to write to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="The content to write to the destination file, replacing any existing content.",
            ),
        },
        required=["file_path"],
    ),
)


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:

        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if os.path.isdir(target_file): 
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        if not valid_target_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if isinstance(content, list):
            content = content[0]
        with open(target_file, "w") as file: 
            file.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'


    except Exception as e:
        raise RuntimeError(f"Error: {e}")