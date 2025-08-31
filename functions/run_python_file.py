import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file within the working directory and returns the output from the interpreter.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional arguments to pass to the Python file.",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    try:
        working_dir = os.path.abspath(working_directory)
        target_dir = os.path.abspath(os.path.join(working_directory, file_path))
        common_path = os.path.commonpath([working_dir, target_dir])
        if common_path != working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(file_path):
            return f'Error: File "{file_path}" not found.'
        if os.path.isfile(file_path) and not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        command = ["python", file_path] + args
        completed_process = subprocess.run(
            command,
            cwd=working_directory,
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        if not completed_process.stdout and not completed_process.stderr:
            return "No output produced."
        return f"STDOUT: {completed_process.stdout} STDERR: {completed_process.stderr}"

    except subprocess.CalledProcessError as e:
        return f"Proccess exited with code {str(e)}"
    except subprocess.TimeoutExpired:
        return "Error: Script execution timed out after 30 seconds"
    except Exception as e:
        return f"Error: executing Python file: {str(e)}"
